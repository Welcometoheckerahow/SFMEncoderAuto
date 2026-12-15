"""SFM Auto-Encoder — reconstructed desktop application.

Copyright (c) 2026 SFM Auto-Encoder contributors.
Licensed under the MIT License. See LICENSE in the repository root.
"""
from __future__ import annotations
import json, os, queue, subprocess, sys, threading, time
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from sfm_core import Watcher, probe_ffmpeg, encode_sequence, EncodeCancelled

APP_TITLE = "SFM Auto-Encoder"
APP_DIR = Path(os.getenv("APPDATA", str(Path.home()))) / "SFM-Auto-Encoder"
CONFIG_PATH = APP_DIR / "config.json"
GREEN, RED, GRAY = "#1e9e55", "#c0392b", "#6b7280"
QUALITY = {"Высокое (CRF 16)": 16, "Хорошее (CRF 18)": 18, "Сбалансированное (CRF 21)": 21, "Компактное (CRF 23)": 23}
ENCODERS = {"CPU (x264) — лучшее качество": "libx264", "NVIDIA (NVENC)": "h264_nvenc", "AMD (AMF)": "h264_amf", "Intel (QSV)": "h264_qsv", "MPEG-4": "mpeg4"}
FPS_VALUES = ["24", "23.976", "25", "29.97", "30", "48", "50", "59.94", "60"]

class Switch(tk.Canvas):
    def __init__(self, master, value=True, command=None, **kwargs):
        super().__init__(master, width=92, height=48, bg=master.cget("bg"), highlightthickness=0, **kwargs)
        self.value, self.command, self._pos = bool(value), command, 1.0 if value else 0.0
        self.bind("<Button-1>", self._click); self._draw()
    def _click(self, _event=None):
        self.set(not self.value)
        if self.command: self.command(self.value)
    def set(self, value): self.value=bool(value); self._pos=1.0 if self.value else 0.0; self._draw()
    def _draw(self):
        self.delete("all"); color = "#2ecc71" if self.value else "#8a8f98"
        self.create_oval(2, 2, 90, 46, fill=color, outline=color)
        x = 68 if self.value else 24
        self.create_oval(x-18, 5, x+18, 41, fill="white", outline="white")

class App:
    def __init__(self, root):
        self.root=root; self.root.title(APP_TITLE); self.root.geometry("700x780"); self.root.minsize(620,700)
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.cfg=self.load_config(); self.ui_q=queue.Queue(); self.jobs=queue.Queue(); self.current_job=None; self.cancel_event=None
        self.watcher=None; self.last_output=""; self.ffmpeg_path=self.cfg.get("ffmpeg_path", ""); self.ffver="FFmpeg не выбран"
        self.build_ui(); self.refresh_ffmpeg(); self.worker=threading.Thread(target=self.worker_loop,daemon=True); self.worker.start(); self.pump()
        if self.start_var.get(): self.on_switch(True)
    def load_config(self):
        try: return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        except Exception: return {}
    def sync_cfg(self):
        self.cfg.update(watch_folders=self.folders(), fps=self.fps_var.get(), encoder=self.enc_var.get(), quality=self.quality_var.get(), quiet_seconds=self.quiet_var.get(), out_dir=self.outdir_var.get(), with_audio=self.audio_var.get(), delete_frames=self.delete_var.get(), start_enabled=self.start_var.get(), ffmpeg_path=self.ffmpeg_path)
        APP_DIR.mkdir(parents=True,exist_ok=True); CONFIG_PATH.write_text(json.dumps(self.cfg,ensure_ascii=False,indent=2),encoding="utf-8")
    def build_ui(self):
        self.root.configure(bg="#f1f1f1"); style=ttk.Style(); style.theme_use("vista")
        style.configure("TFrame",background="#f1f1f1"); style.configure("TLabel",background="#f1f1f1",font=("Segoe UI",9)); style.configure("TLabelframe",background="#f1f1f1"); style.configure("TLabelframe.Label",background="#f1f1f1",font=("Segoe UI",9))
        head=ttk.Frame(self.root,padding=(14,8,14,4)); head.pack(fill="x")
        self.switch=Switch(head,self.cfg.get("start_enabled",True),self.on_switch); self.switch.pack(side="left",padx=(0,14))
        ttk.Label(head,text=APP_TITLE,font=("Segoe UI",15,"bold")).pack(anchor="w",pady=(4,0))
        self.status=ttk.Label(head,text="Выключено",foreground=GRAY); self.status.pack(anchor="w")
        ff=ttk.LabelFrame(self.root,text="ffmpeg",padding=10); ff.pack(fill="x",padx=16,pady=8)
        self.ff_label=ttk.Label(ff,text=self.ffver,foreground=GREEN,wraplength=550); self.ff_label.pack(side="left",fill="x",expand=True)
        ttk.Button(ff,text="Указать...",command=self.choose_ffmpeg).pack(side="right")
        folders=ttk.LabelFrame(self.root,text="Папки рендера SFM (куда SFM сохраняет кадры)",padding=10); folders.pack(fill="x",padx=16,pady=8)
        left=ttk.Frame(folders); left.pack(side="left",fill="both",expand=True)
        self.listbox=tk.Listbox(left,height=3,activestyle="none",font=("Segoe UI",9)); self.listbox.pack(fill="both",expand=True)
        for p in self.cfg.get("watch_folders",[]): self.listbox.insert("end",p)
        right=ttk.Frame(folders); right.pack(side="right",padx=(10,0)); ttk.Button(right,text="Добавить...",command=self.add_folder).pack(fill="x",pady=2); ttk.Button(right,text="Убрать",command=self.remove_folder).pack(fill="x",pady=2)
        video=ttk.LabelFrame(self.root,text="Настройки видео",padding=10); video.pack(fill="x",padx=16,pady=8)
        self.fps_var=tk.StringVar(value=self.cfg.get("fps","24")); self.enc_var=tk.StringVar(value=self.cfg.get("encoder","CPU (x264) — лучшее качество")); self.quality_var=tk.StringVar(value=self.cfg.get("quality","Высокое (CRF 16)")); self.quiet_var=tk.IntVar(value=self.cfg.get("quiet_seconds",45)); self.outdir_var=tk.StringVar(value=self.cfg.get("out_dir",str(Path.home()/"Downloads"))); self.audio_var=tk.BooleanVar(value=self.cfg.get("with_audio",True)); self.delete_var=tk.BooleanVar(value=self.cfg.get("delete_frames",False)); self.start_var=tk.BooleanVar(value=self.cfg.get("start_enabled",True))
        def field(row,label,widget,hint=""):
            ttk.Label(video,text=label).grid(row=row,column=0,sticky="w",pady=5); widget.grid(row=row,column=1,sticky="w",pady=3)
            if hint: ttk.Label(video,text=hint,foreground=GRAY).grid(row=row,column=2,sticky="w",padx=8)
        field(0,"FPS ролика:",ttk.Combobox(video,textvariable=self.fps_var,values=FPS_VALUES,width=10,state="readonly"),"(как в настройках экспорта SFM)")
        field(1,"Кодировщик:",ttk.Combobox(video,textvariable=self.enc_var,values=list(ENCODERS),width=31,state="readonly"))
        field(2,"Качество:",ttk.Combobox(video,textvariable=self.quality_var,values=list(QUALITY),width=19,state="readonly"))
        field(3,"Ждать после последнего кадра (сек):",ttk.Spinbox(video,from_=1,to=3600,textvariable=self.quiet_var,width=8),"для медленных кадров программа сама ждёт дольше")
        outrow=ttk.Frame(video); ttk.Entry(outrow,textvariable=self.outdir_var,width=26).pack(side="left"); ttk.Button(outrow,text="Выбрать...",command=self.choose_outdir).pack(side="left",padx=5); ttk.Button(outrow,text="Сброс",command=lambda:self.outdir_var.set("")).pack(side="left")
        field(4,"Папка для MP4:",outrow); ttk.Label(video,text="пусто — MP4 появится в папке с кадрами",foreground=GRAY).grid(row=5,column=1,sticky="w")
        ttk.Checkbutton(video,text="Добавлять звук (.wav из папки с кадрами)",variable=self.audio_var).grid(row=6,column=0,columnspan=3,sticky="w",pady=(10,2))
        ttk.Checkbutton(video,text="Удалять кадры после успешного кодирования",variable=self.delete_var).grid(row=7,column=0,columnspan=3,sticky="w",pady=2)
        ttk.Checkbutton(video,text="Включать слежение при запуске программы",variable=self.start_var).grid(row=8,column=0,columnspan=3,sticky="w",pady=2)
        actions=ttk.Frame(self.root,padding=(16,4)); actions.pack(fill="x")
        ttk.Button(actions,text="Кодировать папку вручную...",command=self.manual_encode).pack(side="left"); self.cancel_btn=ttk.Button(actions,text="Отменить кодирование",command=self.cancel_current,state="disabled"); self.cancel_btn.pack(side="left",padx=8); self.open_btn=ttk.Button(actions,text="Показать готовое видео",command=self.show_output,state="disabled"); self.open_btn.pack(side="left"); ttk.Button(actions,text="Проверка перед рендером",command=self.pre_render_check).pack(side="right")
        self.progress=ttk.Progressbar(self.root,mode="indeterminate"); self.progress.pack(fill="x",padx=16,pady=8)
        ttk.Label(self.root,text="Журнал").pack(anchor="w",padx=24,pady=(4,2)); logframe=ttk.Frame(self.root,padding=(20,0,16,12)); logframe.pack(fill="both",expand=True)
        self.log_text=tk.Text(logframe,height=8,wrap="word",font=("Consolas",9)); scroll=ttk.Scrollbar(logframe,command=self.log_text.yview); self.log_text.configure(yscrollcommand=scroll.set); self.log_text.pack(side="left",fill="both",expand=True); scroll.pack(side="right",fill="y")
        self.log("Программа запущена. Выберите FFmpeg и папки рендера SFM.")
    def folders(self): return list(self.listbox.get(0,"end"))
    def log(self,msg): self.ui_q.put(("log",f"[{time.strftime('%H:%M:%S')}] {msg}"))
    def set_status(self,msg,color=GRAY): self.ui_q.put(("status",msg,color))
    def refresh_ffmpeg(self):
        try:
            info=probe_ffmpeg(self.ffmpeg_path); self.ffmpeg_path=info.path; self.ffver=info.version; self.ff_label.config(text=f"Найден: {info.version}\n{info.path}",foreground=GREEN)
            self.log("FFmpeg обнаружен.")
        except Exception as e: self.ff_label.config(text="FFmpeg не найден. Укажите путь к ffmpeg.exe.",foreground=RED); self.log(str(e))
    def choose_ffmpeg(self):
        p=filedialog.askopenfilename(title="Выберите ffmpeg.exe",filetypes=[("FFmpeg","ffmpeg.exe"),("Все файлы","*.*")])
        if p: self.ffmpeg_path=p; self.refresh_ffmpeg(); self.sync_cfg()
    def choose_outdir(self):
        p=filedialog.askdirectory(title="Папка для MP4")
        if p: self.outdir_var.set(p); self.sync_cfg()
    def add_folder(self):
        p=filedialog.askdirectory(title="Папка рендера SFM")
        if p and p not in self.folders(): self.listbox.insert("end",p); self.sync_cfg()
    def remove_folder(self):
        sel=self.listbox.curselection()
        if sel: self.listbox.delete(sel[0]); self.sync_cfg()
    def on_switch(self,value):
        self.switch.set(value)
        if value:
            folders=self.folders()
            if not folders: self.switch.set(False); self.set_status("Добавьте хотя бы одну папку рендера",RED); return
            if not self.ffmpeg_path:
                try: self.ffmpeg_path=probe_ffmpeg("").path
                except Exception: self.switch.set(False); self.set_status("Сначала укажите FFmpeg",RED); return
            if self.watcher: self.watcher.stop()
            self.watcher=Watcher(folders,lambda p:self.jobs.put((p,True)),quiet_seconds=self.quiet_var.get()); self.watcher.start(); self.set_status("Включено — жду рендер SFM...",GREEN); self.log("Слежение включено. Уже существующие кадры не трогаю — кодирую только новые рендеры.")
        else:
            if self.watcher: self.watcher.stop(); self.watcher=None
            self.set_status("Слежение выключено",GRAY); self.log("Слежение выключено.")
        self.sync_cfg()
    def manual_encode(self):
        p=filedialog.askdirectory(title="Выберите папку с кадрами SFM")
        if p: self.jobs.put((p,False))
    def cancel_current(self):
        if self.cancel_event: self.cancel_event.set(); self.log("Запрошена отмена кодирования...")
    def worker_loop(self):
        while True:
            folder,automatic=self.jobs.get()
            try: self.process_job(folder,automatic)
            except Exception as e: self.log(f"Ошибка задания: {e}"); self.set_status("Ошибка кодирования",RED)
            finally: self.ui_q.put(("finished",None))
    def process_job(self,folder,automatic):
        if not self.ffmpeg_path: self.log("FFmpeg не выбран — задание пропущено."); return
        self.cancel_event=threading.Event(); self.ui_q.put(("working",None)); self.log(f"Подготовка папки: {folder}")
        from sfm_core import pick_sequence
        frames=pick_sequence(folder)
        if not frames: self.log("В папке нет кадров — пропускаю."); return
        outdir=Path(self.outdir_var.get()) if self.outdir_var.get().strip() else Path(folder)
        out=outdir/(Path(folder).name+".mp4")
        result=encode_sequence(folder,self.ffmpeg_path,str(out),float(self.fps_var.get()),ENCODERS[self.enc_var.get()],QUALITY[self.quality_var.get()],self.audio_var.get(),self.cancel_event,log=self.log)
        self.last_output=result.output; self.log(f"Готово: {result.output} ({result.frame_count} кадров, {result.duration:.1f} сек)")
        if self.delete_var.get():
            for frame in frames:
                try: frame.unlink()
                except OSError as e: self.log(f"Не удалось удалить {frame.name}: {e}")
            self.log("Исходные кадры удалены.")
        self.set_status("Кодирование завершено",GREEN); self.ui_q.put(("output",result.output))
    def pump(self):
        try:
            while True:
                kind,data=self.ui_q.get_nowait()
                if kind=="log": self.log_text.insert("end",data+"\n"); self.log_text.see("end")
                elif kind=="status": self.status.config(text=data[0],foreground=data[1])
                elif kind=="working": self.progress.start(12); self.cancel_btn.config(state="normal")
                elif kind=="finished": self.progress.stop(); self.cancel_btn.config(state="disabled"); self.cancel_event=None
                elif kind=="output": self.open_btn.config(state="normal")
        except queue.Empty: pass
        self.root.after(100,self.pump)
    def show_output(self):
        if self.last_output and Path(self.last_output).exists():
            if os.name=="nt": os.startfile(self.last_output)
            elif sys.platform=="darwin": subprocess.Popen(["open",self.last_output])
            else: subprocess.Popen(["xdg-open",self.last_output])
    def pre_render_check(self):
        problems=[]
        if not self.ffmpeg_path: problems.append("Не выбран FFmpeg")
        if not self.folders(): problems.append("Не добавлены папки рендера")
        for p in self.folders():
            if not Path(p).is_dir(): problems.append(f"Папка не существует: {p}")
        text="Проверка пройдена. Программа готова к работе." if not problems else "Обнаружены проблемы:\n\n"+"\n".join("• "+x for x in problems)
        (messagebox.showinfo if not problems else messagebox.showwarning)("Проверка перед рендером",text)
    def on_close(self):
        if self.watcher: self.watcher.stop()
        self.cancel_current()
        try: self.sync_cfg()
        except Exception: pass
        self.root.destroy()

def main():
    root=tk.Tk(); App(root); root.mainloop()
if __name__=="__main__": main()
