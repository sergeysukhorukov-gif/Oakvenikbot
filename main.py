import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters
import csv
import io
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from datetime import datetime
import json
import os

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Структура данных для хранения результатов
class BotData:
    def __init__(self):
        self.button_presses = {}  # {user_id: {button_id: count}}
        self.text_messages = {}   # {user_id: [messages]}
        self.button_states = {}   # {button_id: icon_state}
    
    def increment_button(self, user_id, button_id):
        if user_id not in self.button_presses:
            self.button_presses[user_id] = {}
        if button_id not in self.button_presses[user_id]:
            self.button_presses[user_id][button_id] = 0
        self.button_presses[user_id][button_id] += 1
    
    def add_text_message(self, user_id, message):
        if user_id not in self.text_messages:
            self.text_messages[user_id] = []
        self.text_messages[user_id].append({
            'text': message,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
    
    def get_user_data(self, user_id):
        button_data = self.button_presses.get(user_id, {})
        text_data = self.text_messages.get(user_id, [])
        return button_data, text_data
    
    def generate_csv(self, user_id):
        button_data, text_data = self.get_user_data(user_id)        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Заголовки CSV
        writer.writerow(['Тип', 'Данные', 'Количество/Время'])
        writer.writerow([])
        
        # Данные кнопок
        writer.writerow(['КНОПКИ', '', ''])
        for button_id, count in sorted(button_data.items()):
            writer.writerow([f'Кнопка {button_id}', f'Нажатий: {count}', ''])
        
        writer.writerow([])
        
        # Текстовые сообщения
        writer.writerow(['ТЕКСТОВЫЕ СООБЩЕНИЯ', '', ''])
        for msg in text_data:
            writer.writerow(['Сообщение', msg['text'], msg['timestamp']])
        
        return output.getvalue()
    
    def generate_pdf(self, user_id):
        button_data, text_data = self.get_user_data(user_id)
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        elements = []
        styles = getSampleStyleSheet()
        
        # Заголовок
        title = Paragraph(f"Отчёт пользователя {user_id}", styles['Title'])
        elements.append(title)
        elements.append(Paragraph(f"Дата: {datetime.now().strftime('%d.%m.%Y %H:%M')}", styles['Normal']))
        elements.append(Paragraph("", styles['Normal']))
        
        # Таблица кнопок
        elements.append(Paragraph("Статистика нажатий кнопок:", styles['Heading2']))
        
        if button_
            button_table_data = [['Кнопка', 'Количество нажатий']]
            for button_id, count in sorted(button_data.items()):
                button_table_data.append([f'Кнопка {button_id}', str(count)])
            
            button_table = Table(button_table_data)
            button_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(button_table)
        else:
            elements.append(Paragraph("Нет данных о нажатиях кнопок", styles['Normal']))
        
        elements.append(Paragraph("", styles['Normal']))
        
        # Таблица текстовых сообщений
        elements.append(Paragraph("Текстовые сообщения:", styles['Heading2']))
        
        if text_
            text_table_data = [['Сообщение', 'Время']]
            for msg in text_data:
                text_table_data.append([msg['text'], msg['timestamp']])
            
            text_table = Table(text_table_data)
            text_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightblue),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(text_table)
        else:
            elements.append(Paragraph("Нет текстовых сообщений", styles['Normal']))
        
        doc.build(elements)
        buffer.seek(0)
        return buffer

# Создание экземпляра данных бота
bot_data = BotData()

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    keyboard = [
        [
            InlineKeyboardButton("📊 Отчёт CSV", callback_data='report_csv'),
            InlineKeyboardButton("📄 Отчёт PDF", callback_data='report_pdf')
        ],
        [
            InlineKeyboardButton("🔄 Сбросить данные", callback_data='reset_data')        ]
    ]
    
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        '👋 Добро пожаловать в бота!\n\n'
        'Ниже представлены 5 рядов по 10 кнопок. Нажимайте на них!\n'
        'Также вы можете отправлять текстовые сообщения.\n'
        'Для получения отчётов используйте кнопки ниже.',
        reply_markup=reply_markup
    )
    
    # Отправка кнопок
    await send_buttons(update, context)

async def send_buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отправка 5 рядов по 10 кнопок"""
    for row in range(5):
        keyboard = []
        for col in range(10):
            button_id = f"{row}_{col}"
            # Иконки меняются в зависимости от состояния
            icon = "⚪" if button_id not in bot_data.button_states else "🔴"
            keyboard.append(
                InlineKeyboardButton(f"{icon} {button_id}", callback_data=f'button_{button_id}')
            )
        
        reply_markup = InlineKeyboardMarkup([keyboard])
        await update.message.reply_text(f'Ряд {row + 1} из 5:', reply_markup=reply_markup)

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик нажатий на кнопки"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data.startswith('button_'):
        # Обработка нажатия на кнопку
        button_id = data.replace('button_', '')
        user_id = query.from_user.id
        
        # Сохранение данных
        bot_data.increment_button(user_id, button_id)
        
        # Изменение иконки кнопки
        bot_data.button_states[button_id] = not bot_data.button_states.get(button_id, False)
        
        # Обновление кнопки с новой иконкой        icon = "🔴" if bot_data.button_states[button_id] else "⚪"
        
        keyboard = [[InlineKeyboardButton(f"{icon} {button_id}", callback_data=f'button_{button_id}')]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await query.edit_message_text(
            text=f'Ряд {button_id.split("_")[0]} из 5:',
            reply_markup=reply_markup
        )
        
        await query.message.reply_text(f'✅ Вы нажали на кнопку {button_id}!')
    
    elif data == 'report_csv':
        # Генерация CSV отчёта
        user_id = query.from_user.id
        csv_data = bot_data.generate_csv(user_id)
        
        # Отправка CSV файла
        csv_buffer = io.BytesIO(csv_data.encode('utf-8'))
        await query.message.reply_document(
            document=csv_buffer,
            filename=f'report_{user_id}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        )
    
    elif data == 'report_pdf':
        # Генерация PDF отчёта
        user_id = query.from_user.id
        pdf_buffer = bot_data.generate_pdf(user_id)
        
        # Отправка PDF файла
        await query.message.reply_document(
            document=pdf_buffer,
            filename=f'report_{user_id}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        )
    
    elif data == 'reset_data':
        # Сброс данных пользователя
        user_id = query.from_user.id
        if user_id in bot_data.button_presses:
            del bot_data.button_presses[user_id]
        if user_id in bot_data.text_messages:
            del bot_data.text_messages[user_id]
        
        await query.message.reply_text('✅ Данные успешно сброшены!')

async def text_message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик текстовых сообщений"""
    user_id = update.message.from_user.id
    text = update.message.text
        # Сохранение текстового сообщения
    bot_data.add_text_message(user_id, text)
    
    await update.message.reply_text(
        f'✅ Ваше сообщение сохранено!\n'
        f'Сообщение: "{text}"'
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    await update.message.reply_text(
        '🆘 Помощь по боту:\n\n'
        '🔹 Нажимайте на кнопки для сбора статистики\n'
        '🔹 Отправляйте текстовые сообщения - они тоже сохраняются\n'
        '🔹 Используйте кнопки "Отчёт CSV" и "Отчёт PDF" для получения отчётов\n'
        '🔹 Кнопка "Сбросить данные" очистит вашу статистику\n'
        '🔹 Команда /start - перезапуск бота\n'
        '🔹 Команда /help - эта справка'
    )

def main():
    """Основная функция запуска бота"""
    # Токен вашего бота (замените на свой)
    TOKEN = "YOUR_BOT_TOKEN_HERE"
    
    # Создание приложения
    application = Application.builder().token(TOKEN).build()
    
    # Регистрация обработчиков
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CallbackQueryHandler(button_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_message_handler))
    
    # Запуск бота
    logger.info("Бот запущен...")
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
