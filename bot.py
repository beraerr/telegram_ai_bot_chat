import os
import logging
import asyncio
from pathlib import Path
from typing import Dict, List, Optional
from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ContextTypes,
)
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Configuration
DROPS_FOLDER = Path(__file__).parent / "drops"
DROPS_FOLDER.mkdir(exist_ok=True)

# Store user states
user_states: Dict[int, Dict] = {}


class DropsFolderHandler(FileSystemEventHandler):
    """Monitor the drops folder for changes"""
    
    def __init__(self, app: Application):
        self.app = app
        self.observer = None
    
    def on_created(self, event):
        if event.is_directory:
            logger.info(f"New folder created: {event.src_path}")
    
    def on_deleted(self, event):
        if event.is_directory:
            logger.info(f"Folder deleted: {event.src_path}")
    
    def on_modified(self, event):
        if event.is_directory:
            logger.info(f"Folder modified: {event.src_path}")
    
    def start_monitoring(self):
        """Start monitoring the drops folder"""
        self.observer = Observer()
        self.observer.schedule(self, str(DROPS_FOLDER), recursive=True)
        self.observer.start()
        logger.info(f"Started monitoring: {DROPS_FOLDER}")
    
    def stop_monitoring(self):
        """Stop monitoring"""
        if self.observer:
            self.observer.stop()
            self.observer.join()


def get_districts() -> List[str]:
    """Get list of districts (folders) that contain photos"""
    districts = []
    if not DROPS_FOLDER.exists():
        return districts
    
    for folder in DROPS_FOLDER.iterdir():
        if folder.is_dir():
            # Check if folder has any image files
            image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}
            has_images = any(
                f.suffix.lower() in image_extensions 
                for f in folder.rglob('*') 
                if f.is_file()
            )
            if has_images:
                districts.append(folder.name)
    
    return sorted(districts)


def get_products(district: str) -> List[str]:
    """Get list of products (subfolders) in a district"""
    products = []
    district_path = DROPS_FOLDER / district
    
    if not district_path.exists():
        return products
    
    for folder in district_path.iterdir():
        if folder.is_dir():
            # Check if folder has any image files
            image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}
            has_images = any(
                f.suffix.lower() in image_extensions 
                for f in folder.rglob('*') 
                if f.is_file()
            )
            if has_images:
                products.append(folder.name)
    
    return sorted(products)


def get_product_images(district: str, product: str) -> List[Path]:
    """Get all image files from a product folder"""
    product_path = DROPS_FOLDER / district / product
    images = []
    
    if not product_path.exists():
        return images
    
    image_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.webp', '.bmp'}
    for file in product_path.rglob('*'):
        if file.is_file() and file.suffix.lower() in image_extensions:
            images.append(file)
    
    return sorted(images)


async def send_animated_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    text: str,
    reply_markup: Optional[InlineKeyboardMarkup] = None
):
    """Send a message with animation effect"""
    if update.callback_query:
        # Edit message with animation
        await update.callback_query.answer()
        await update.callback_query.edit_message_text(
            text=text,
            reply_markup=reply_markup
        )
    else:
        await update.message.reply_text(
            text=text,
            reply_markup=reply_markup
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    user_id = update.effective_user.id
    user_states[user_id] = {"state": "main"}
    
    text = "🛒 Welcome to our Grocery Store Bot! 🛒\n\nWhat would you like to do?"
    
    keyboard = [
        [
            InlineKeyboardButton("🛍️ Buy a Drop", callback_data="buy_drop"),
            InlineKeyboardButton("💬 Chat with Operator", callback_data="chat_operator")
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        text=text,
        reply_markup=reply_markup
    )


async def show_districts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Show districts menu"""
    districts = get_districts()
    
    if not districts:
        text = "📍 No districts available at the moment.\n\nPlease add some folders with photos in the drops directory."
        keyboard = [[InlineKeyboardButton("🔙 Back to Main Menu", callback_data="main_menu")]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await send_animated_message(update, context, text, reply_markup)
        return
    
    text = "📍 Choose a district in Warsaw:\n\n"
    keyboard = []
    
    # Create buttons in rows of 2
    for i in range(0, len(districts), 2):
        row = []
        row.append(InlineKeyboardButton(
            f"📍 {districts[i]}",
            callback_data=f"district_{districts[i]}"
        ))
        if i + 1 < len(districts):
            row.append(InlineKeyboardButton(
                f"📍 {districts[i + 1]}",
                callback_data=f"district_{districts[i + 1]}"
            ))
        keyboard.append(row)
    
    keyboard.append([InlineKeyboardButton("🔙 Back to Main Menu", callback_data="main_menu")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await send_animated_message(update, context, text, reply_markup)


async def show_products(update: Update, context: ContextTypes.DEFAULT_TYPE, district: str):
    """Show products menu for a district"""
    products = get_products(district)
    
    if not products:
        text = f"📦 No products available in {district}.\n\nPlease add product folders with photos."
        keyboard = [
            [InlineKeyboardButton("🔙 Back to Districts", callback_data="buy_drop")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await send_animated_message(update, context, text, reply_markup)
        return
    
    text = f"📦 Available products in {district}:\n\n"
    keyboard = []
    
    # Create buttons in rows of 2
    for i in range(0, len(products), 2):
        row = []
        row.append(InlineKeyboardButton(
            f"📦 {products[i]}",
            callback_data=f"product_{district}_{products[i]}"
        ))
        if i + 1 < len(products):
            row.append(InlineKeyboardButton(
                f"📦 {products[i + 1]}",
                callback_data=f"product_{district}_{products[i + 1]}"
            ))
        keyboard.append(row)
    
    keyboard.append([InlineKeyboardButton("🔙 Back to Districts", callback_data="buy_drop")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await send_animated_message(update, context, text, reply_markup)


async def show_product_details(update: Update, context: ContextTypes.DEFAULT_TYPE, district: str, product: str):
    """Show product images and payment option"""
    images = get_product_images(district, product)
    
    if not images:
        text = f"❌ No images found for {product} in {district}."
        keyboard = [
            [InlineKeyboardButton("🔙 Back to Products", callback_data=f"district_{district}")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await send_animated_message(update, context, text, reply_markup)
        return
    
    # Send images
    for image_path in images:
        try:
            with open(image_path, 'rb') as photo:
                await context.bot.send_photo(
                    chat_id=update.effective_chat.id,
                    photo=photo
                )
        except Exception as e:
            logger.error(f"Error sending image {image_path}: {e}")
    
    # Send payment message
    text = f"💳 Ready to purchase {product} from {district}?\n\nClick below to proceed with payment:"
    keyboard = [
        [InlineKeyboardButton("💳 Proceed to Payment", callback_data=f"payment_{district}_{product}")],
        [InlineKeyboardButton("🔙 Back to Products", callback_data=f"district_{district}")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.callback_query.answer()
    await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=text,
        reply_markup=reply_markup
    )


async def handle_payment(update: Update, context: ContextTypes.DEFAULT_TYPE, district: str, product: str):
    """Handle payment process"""
    text = f"💳 Payment for {product} from {district}\n\n" \
           f"Payment processing will be implemented here.\n\n" \
           f"Thank you for your purchase! 🎉"
    
    keyboard = [
        [InlineKeyboardButton("🛍️ Buy Another Drop", callback_data="buy_drop")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await send_animated_message(update, context, text, reply_markup)


async def handle_chat_operator(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle chat with operator"""
    text = "💬 Chat with Operator\n\n" \
           "Our operator will be with you shortly. Please wait...\n\n" \
           "In the meantime, you can continue shopping!"
    
    keyboard = [
        [InlineKeyboardButton("🛍️ Buy a Drop", callback_data="buy_drop")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="main_menu")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await send_animated_message(update, context, text, reply_markup)


async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks"""
    query = update.callback_query
    data = query.data
    user_id = update.effective_user.id
    
    # Add small delay for animation effect
    await asyncio.sleep(0.2)
    
    if data == "main_menu":
        user_states[user_id] = {"state": "main"}
        text = "🛒 Welcome to our Grocery Store Bot! 🛒\n\nWhat would you like to do?"
        keyboard = [
            [
                InlineKeyboardButton("🛍️ Buy a Drop", callback_data="buy_drop"),
                InlineKeyboardButton("💬 Chat with Operator", callback_data="chat_operator")
            ]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        await send_animated_message(update, context, text, reply_markup)
    
    elif data == "buy_drop":
        user_states[user_id] = {"state": "districts"}
        await show_districts(update, context)
    
    elif data == "chat_operator":
        await handle_chat_operator(update, context)
    
    elif data.startswith("district_"):
        district = data.replace("district_", "")
        user_states[user_id] = {"state": "products", "district": district}
        await show_products(update, context, district)
    
    elif data.startswith("product_"):
        parts = data.replace("product_", "").split("_", 1)
        if len(parts) == 2:
            district = parts[0]
            product = parts[1]
            user_states[user_id] = {"state": "product_details", "district": district, "product": product}
            await show_product_details(update, context, district, product)
    
    elif data.startswith("payment_"):
        parts = data.replace("payment_", "").split("_", 1)
        if len(parts) == 2:
            district = parts[0]
            product = parts[1]
            await handle_payment(update, context, district, product)


def main():
    """Start the bot"""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        logger.error("TELEGRAM_BOT_TOKEN not found in environment variables!")
        logger.error("Please create a .env file with your bot token.")
        return
    
    # Create application
    application = Application.builder().token(token).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CallbackQueryHandler(button_callback))
    
    # Start file system monitoring
    folder_handler = DropsFolderHandler(application)
    folder_handler.start_monitoring()
    
    # Start the bot
    logger.info("Bot is starting...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)
    
    # Stop monitoring when bot stops
    folder_handler.stop_monitoring()


if __name__ == "__main__":
    main()
