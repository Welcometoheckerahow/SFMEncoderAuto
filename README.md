# SFM Auto-Encoder

**Automatic Source Filmmaker Render Watcher & MP4 Encoder**

[English](#english) | [Русский](#русский)

---

# English

## About

**SFM Auto-Encoder** is a Windows desktop application designed to automate the process of converting Source Filmmaker (SFM) rendered image sequences into MP4 videos.

The application monitors selected SFM render folders, detects newly rendered frames, and automatically processes them using FFmpeg.

The goal is to make video encoding easier, faster, and more convenient for Source Filmmaker users.

## Features

- **Automatic Render Detection** — monitors selected folders for new rendered frames.
- **Automatic MP4 Encoding** — converts image sequences into MP4 videos.
- **Multiple FPS Options** — configure the output video's frame rate.
- **Encoder Selection** — choose between CPU (x264) and other available encoding methods.
- **Quality Settings** — adjust encoding quality using CRF.
- **Audio Support** — automatically add WAV audio from the render folder.
- **Automatic Cleanup** — optionally delete frames after successful encoding.
- **Manual Encoding** — manually select a folder and start encoding.
- **Encoding Cancellation** — cancel an ongoing encoding operation.
- **FFmpeg Integration** — uses FFmpeg for video processing.

## Requirements

- Windows 10 or Windows 11.
- Python 3.10 or newer (for running from source).
- FFmpeg.
- Source Filmmaker (for rendering content).

## Installation

### Option 1: Download the executable

1. Download the latest release from the GitHub Releases page.
2. Extract the downloaded archive if necessary.
3. Run `SFM Auto-Encoder.exe`.
4. Configure your FFmpeg executable path if it is not detected automatically.
5. Add your SFM render folders.

### Option 2: Run from source

Clone the repository:

```bash
git clone https://github.com/YOUR_USERNAME/SFM-Auto-Encoder.git
cd SFM-Auto-Encoder
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python src/sfm_encoder.py
```

Make sure FFmpeg is installed and accessible to the application.

## How to Use

1. Launch SFM Auto-Encoder.
2. Enable automatic monitoring.
3. Add the folders where Source Filmmaker saves rendered frames.
4. Select the desired FPS.
5. Choose an encoder.
6. Configure video quality.
7. Set the delay after the last rendered frame.
8. Select the output folder for MP4 videos.
9. Start rendering in Source Filmmaker.

The application will detect new frames and encode them automatically.

You can also use the manual encoding button to process an existing render folder.

## Configuration

Available settings include:

| Setting | Description |
|---|---|
| FPS | Output video frame rate |
| Encoder | Video encoding method |
| Quality | Encoding quality (CRF) |
| Render Delay | Time to wait after the last frame |
| Output Folder | Destination for MP4 files |
| Add Audio | Include WAV audio from the render folder |
| Delete Frames | Remove frames after successful encoding |
| Auto Monitoring | Enable automatic folder monitoring |

## Contributing

Contributions, suggestions, bug reports, and improvements are welcome!

If you want to contribute:

1. Fork the repository.
2. Create a new branch.
3. Make your changes.
4. Test your changes.
5. Submit a Pull Request.

Please describe your changes clearly.

## License

This project is distributed under the MIT License. See the `LICENSE` file for details.

## Disclaimer

This is an independent community project and is not affiliated with or endorsed by Valve Corporation.

Source Filmmaker and related trademarks belong to their respective owners.

---

# Русский

## О проекте

**SFM Auto-Encoder** — это настольное приложение для Windows, предназначенное для автоматизации преобразования последовательностей отрендеренных кадров Source Filmmaker (SFM) в видеоформат MP4.

Программа отслеживает выбранные папки рендера SFM, обнаруживает новые кадры и автоматически обрабатывает их с помощью FFmpeg.

Главная цель проекта — сделать процесс кодирования видео проще, быстрее и удобнее для пользователей Source Filmmaker.

## Возможности

- **Автоматическое обнаружение рендера** — отслеживание выбранных папок на наличие новых кадров.
- **Автоматическое кодирование MP4** — преобразование последовательностей изображений в видео.
- **Настройка FPS** — выбор частоты кадров итогового видео.
- **Выбор кодировщика** — возможность использовать CPU (x264) и другие доступные методы кодирования.
- **Настройка качества** — регулировка качества кодирования через CRF.
- **Поддержка аудио** — автоматическое добавление WAV-аудио из папки рендера.
- **Автоматическая очистка** — возможность удалять кадры после успешного кодирования.
- **Ручное кодирование** — возможность самостоятельно выбрать папку и запустить обработку.
- **Отмена кодирования** — возможность отменить текущую операцию.
- **Интеграция FFmpeg** — использование FFmpeg для обработки видео.

## Требования

- Windows 10 или Windows 11.
- Python 3.10 или новее (для запуска из исходного кода).
- FFmpeg.
- Source Filmmaker (для создания рендеров).

## Установка

### Способ 1: Скачать готовую программу

1. Откройте раздел GitHub Releases.
2. Скачайте последнюю версию программы.
3. Распакуйте архив, если необходимо.
4. Запустите `SFM Auto-Encoder.exe`.
5. Если FFmpeg не обнаружен автоматически, укажите путь к нему.
6. Добавьте папки рендера SFM.

### Способ 2: Запуск из исходного кода

Клонируйте репозиторий:

```bash
git clone https://github.com/YOUR_USERNAME/SFM-Auto-Encoder.git
cd SFM-Auto-Encoder
```

Установите зависимости:

```bash
pip install -r requirements.txt
```

Запустите приложение:

```bash
python src/sfm_encoder.py
```

Убедитесь, что FFmpeg установлен и доступен приложению.

## Как пользоваться

1. Запустите SFM Auto-Encoder.
2. Включите автоматическое отслеживание.
3. Добавьте папки, в которые Source Filmmaker сохраняет отрендеренные кадры.
4. Выберите нужный FPS.
5. Выберите кодировщик.
6. Настройте качество видео.
7. Укажите задержку после последнего кадра.
8. Выберите папку для сохранения MP4.
9. Начните рендер в Source Filmmaker.

Программа обнаружит новые кадры и автоматически начнёт их кодирование.

Также можно воспользоваться кнопкой ручного кодирования для обработки уже существующей папки с кадрами.

## Настройки

| Настройка | Описание |
|---|---|
| FPS | Частота кадров итогового видео |
| Encoder | Метод кодирования видео |
| Quality | Качество кодирования (CRF) |
| Render Delay | Время ожидания после последнего кадра |
| Output Folder | Папка сохранения MP4 |
| Add Audio | Добавление WAV-аудио из папки рендера |
| Delete Frames | Удаление кадров после успешного кодирования |
| Auto Monitoring | Автоматическое отслеживание папок |

## Участие в разработке

Мы приветствуем вклад сообщества, предложения, сообщения об ошибках и улучшения!

Если вы хотите принять участие:

1. Создайте Fork репозитория.
2. Создайте новую ветку.
3. Внесите необходимые изменения.
4. Проверьте работоспособность изменений.
5. Отправьте Pull Request.

Пожалуйста, подробно описывайте внесённые изменения.

## Лицензия

Проект распространяется под лицензией MIT. Подробности находятся в файле `LICENSE`.

## Отказ от ответственности

Это независимый проект сообщества, не связанный с Valve Corporation и не одобренный ею.

Source Filmmaker и связанные с ним товарные знаки принадлежат соответствующим правообладателям.

---

**Made with ❤️ for the Source Filmmaker community.**

**Создано с ❤️ для сообщества Source Filmmaker.**
