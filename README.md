# 🛒 Telegram Grocery Store Bot

A sophisticated Telegram bot system for grocery stores with a dynamic menu system that automatically updates based on folder structure. Perfect for managing product drops and customer interactions.

## ✨ Features

- 🛍️ **Buy a Drop**: Intuitive product browsing by district and category
- 💬 **Chat with Operator**: Direct customer support integration
- 📁 **Dynamic Menu System**: Automatically generates menus from folder structure
- 🎨 **Smooth UI**: Beautiful button-based navigation with transitions
- 📸 **Photo Gallery**: View product images before purchase
- 🔄 **Real-time Updates**: Automatically detects new products and districts
- 🏙️ **Warsaw Districts**: Pre-configured for Warsaw district navigation

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Telegram Bot Token (get one from [@BotFather](https://t.me/botfather))
- `python3-venv` package (for virtual environment)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/beraerr/telegram_ai_bot_chat.git
   cd telegram_ai_bot_chat
   ```

2. **Set up virtual environment:**
   ```bash
   sudo apt install python3-venv  # If not already installed
   ./setup_venv.sh
   ```

3. **Configure your bot token:**
   ```bash
   echo "TELEGRAM_BOT_TOKEN=your_bot_token_here" > .env
   ```

4. **Run the bot:**
   ```bash
   ./run_bot.sh
   ```

## 📁 Project Structure

```
telegram_ai_bot_chat/
├── bot.py              # Main bot application
├── requirements.txt    # Python dependencies
├── setup_venv.sh       # Virtual environment setup script
├── run_bot.sh          # Bot launcher script
├── README.md           # This file
├── .gitignore          # Git ignore rules
└── drops/              # Product storage folder (created automatically)
    ├── District1/
    │   └── Product1/
    │       └── images...
    └── District2/
        └── ...
```

## 🗂️ Folder System

The bot uses a dynamic folder-based system for managing products:

### Structure

```
drops/
├── [District Name]/        # Warsaw district (e.g., "Mokotow")
│   ├── [Product Name]/     # Product category (e.g., "green")
│   │   ├── image1.jpg
│   │   ├── image2.png
│   │   └── ...
│   └── [Product Name 2]/
│       └── ...
└── [District Name 2]/
    └── ...
```

### How It Works

1. **Districts**: Create a folder under `drops/` with the district name
   - Only folders containing at least one image file will appear in the menu
   - Folders are automatically sorted alphabetically

2. **Products**: Create a subfolder under a district folder
   - Product folders must contain at least one image file
   - All images in the folder will be displayed when selected

3. **Real-time Monitoring**: The bot watches the `drops/` folder
   - New folders are automatically detected
   - Removed folders disappear from menus
   - No restart required!

### Example

```
drops/
├── Mokotow/
│   ├── green/
│   │   ├── product1.jpg
│   │   └── product2.jpg
│   └── white/
│       └── product1.jpg
└── Srodmiescie/
    └── red/
        └── product1.jpg
```

This creates:
- **Districts menu**: Mokotow, Srodmiescie
- **Products in Mokotow**: green, white
- **Products in Srodmiescie**: red

## 🎮 Usage

1. Start a conversation with your bot on Telegram
2. Send `/start` command
3. Choose from the main menu:
   - **Buy a Drop**: Browse products by district
   - **Chat with Operator**: Connect with support
4. Navigate through districts and products
5. View product images
6. Proceed to payment

## 🖼️ Supported Image Formats

- JPEG/JPG
- PNG
- GIF
- WEBP
- BMP

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
```

### Customization

Edit `bot.py` to customize:
- Button layouts
- Menu text
- Payment integration
- District filtering

## 🔧 Development

### Running Without Virtual Environment

```bash
pip3 install -r requirements.txt --user
python3 bot.py
```

### Dependencies

- `python-telegram-bot==20.7` - Telegram Bot API
- `watchdog==3.0.0` - File system monitoring
- `python-dotenv==1.0.0` - Environment variable management

## 📝 Notes

- Folders without images are automatically excluded from menus
- The bot must be running to receive messages
- Keep the terminal open while the bot is active
- Use `screen` or `tmux` for background operation

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

This project is open source and available for use.

## 👤 Author

**beraerr**

---

⭐ If you find this project useful, please consider giving it a star!
