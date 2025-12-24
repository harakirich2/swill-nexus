import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from config import BOT_TOKEN
from models import create_pool, init_db, save_user, save_contact_request, get_user_data

# Configure logging
logging.basicConfig(level=logging.INFO)

# FSM States
class Onboarding(StatesGroup):
    business_type = State()
    industry = State()
    budget = State()
    pain_points = State()
    contact = State()

# Initialize bot and dispatcher
bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# Database pool
pool = None

@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer("Welcome to SWILL NEXUS! Let's get started with onboarding.\n\nWhat is your business type?\n1. B2B\n2. B2C\n3. Both")
    await state.set_state(Onboarding.business_type)

@dp.message(Onboarding.business_type)
async def process_business_type(message: types.Message, state: FSMContext):
    business_type = message.text.strip()
    if business_type not in ["B2B", "B2C", "Both"]:
        await message.answer("Please choose: B2B, B2C, or Both")
        return
    await state.update_data(business_type=business_type)
    if business_type == "B2B":
        await message.answer("Great! What industry are you in?\n1. SaaS\n2. E-commerce\n3. Fintech\n4. Other")
        await state.set_state(Onboarding.industry)
    else:
        await message.answer("What is your monthly digital budget?\n1. <$1k\n2. $1-5k\n3. $5k+")
        await state.set_state(Onboarding.budget)

@dp.message(Onboarding.industry)
async def process_industry(message: types.Message, state: FSMContext):
    industry = message.text.strip()
    if industry not in ["SaaS", "E-commerce", "Fintech", "Other"]:
        await message.answer("Please choose: SaaS, E-commerce, Fintech, or Other")
        return
    await state.update_data(industry=industry)
    await message.answer("What is your monthly digital budget?\n1. <$1k\n2. $1-5k\n3. $5k+")
    await state.set_state(Onboarding.budget)

@dp.message(Onboarding.budget)
async def process_budget(message: types.Message, state: FSMContext):
    budget = message.text.strip()
    if budget not in ["<$1k", "$1-5k", "$5k+"]:
        await message.answer("Please choose: <$1k, $1-5k, or $5k+")
        return
    await state.update_data(budget=budget)
    await message.answer("What are your main pain points? (Select all that apply)\n1. Losing leads\n2. Too much manual work\n3. Lack of personalization\n\nReply with numbers separated by commas, e.g., 1,2")
    await state.set_state(Onboarding.pain_points)

@dp.message(Onboarding.pain_points)
async def process_pain_points(message: types.Message, state: FSMContext):
    pain_points_map = {
        "1": "Losing leads",
        "2": "Too much manual work",
        "3": "Lack of personalization"
    }
    selected = [pain_points_map.get(x.strip()) for x in message.text.split(",") if x.strip() in pain_points_map]
    if not selected:
        await message.answer("Please select valid options: 1, 2, or 3")
        return
    data = await state.get_data()
    business_type = data.get("business_type")
    industry = data.get("industry")
    budget = data.get("budget")
    await save_user(pool, message.from_user.id, business_type, industry, budget, selected)
    # Generate simple proposal
    proposal = generate_proposal(business_type, industry, budget, selected)
    await message.answer(f"Thank you! Here's your personalized proposal:\n\n{proposal}")
    # Generate personalized recommendation
    recommendation = generate_recommendation(business_type, industry, budget, selected)
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📞 Contact a Manager", callback_data="contact")]
    ])
    await message.answer(recommendation, reply_markup=keyboard)
    await state.clear()

def generate_proposal(business_type, industry, budget, pain_points):
    package = "Starter"
    if budget == "$5k+":
        package = "Enterprise"
    elif budget == "$1-5k":
        package = "Business"
    pain_text = ", ".join(pain_points)
    return f"Based on your profile ({business_type}, {industry or 'N/A'}, {budget}, pains: {pain_text}), we recommend the {package} package. This will address your needs and boost your efficiency."

def generate_recommendation(business_type, industry, budget, pain_points):
    if business_type == "B2B" and industry == "SaaS" and budget == "$5k+" and "Too much manual work" in pain_points:
        message = "For SaaS companies with a budget over $5k, we implement AI agents to automate support and onboarding, saving up to 40 hours of manual work per week. Want to get a savings calculation for your case? Reply 'Yes' or leave contact for a call."
    elif business_type == "B2B" and industry == "SaaS":
        message = "For SaaS companies, we automate client onboarding and support. We can reduce routine by 70%."
    elif "Too much manual work" in pain_points:
        message = "We will remove routine with AI bots. You will save up to 20 hours per week."
    elif business_type == "B2C" and "Lack of personalization" in pain_points:
        message = "We personalize customer interactions to increase loyalty and conversions."
    elif budget == "$5k+":
        message = "With your budget, we can implement a full enterprise solution with advanced analytics."
    else:
        message = "Based on your needs, our AI solutions will help optimize your business processes."
    return message

@dp.callback_query(lambda c: c.data == "contact")
async def process_contact_callback(callback_query: types.CallbackQuery, state: FSMContext):
    await callback_query.answer()
    await callback_query.message.answer("Please leave your email or phone for contact:")
    await state.set_state(Onboarding.contact)

@dp.message(Onboarding.contact)
async def process_contact(message: types.Message, state: FSMContext):
    contact_info = message.text
    # Get user data from DB
    user_data = await get_user_data(pool, message.from_user.id)
    if user_data:
        business_type = user_data['business_type']
        industry = user_data['industry']
        budget = user_data['budget']
        pain_points = user_data['pain_points'] or []
        # Generate personalized message based on data
        if business_type == "B2B" and industry == "SaaS" and budget == "$5k+" and "Too much manual work" in pain_points:
            response = "Thank you! We will contact you to discuss implementing AI agents in your SaaS."
        else:
            response = "Thank you! We will contact you for a personal consultation."
    else:
        response = "Thank you! We will contact you."
    await save_contact_request(pool, message.from_user.id, contact_info)
    await message.answer(response)
    await state.clear()
    if business_type == "B2B" and industry == "SaaS" and budget == "$5k+" and "Too much manual work" in pain_points:
        message = "Для SaaS-компаний с бюджетом от $5k мы внедряем AI-агентов для автоматизации support и onboarding, экономя до 40 часов ручной работы в неделю. Хотите получить расчёт экономии под ваш кейс? Ответьте 'Да' или оставьте контакт для звонка."
    elif business_type == "B2B" and industry == "SaaS":
        message = "Для SaaS-компаний мы автоматизируем клиентский онбординг и поддержку. Можем сократить рутину на 70%."
    elif "Too much manual work" in pain_points:
        message = "Мы уберём рутину с помощью AI-ботов. Вы сэкономите до 20 часов в неделю."
    elif business_type == "B2C" and "Lack of personalization" in pain_points:
        message = "Мы персонализируем взаимодействие с клиентами для повышения лояльности и конверсий."
    elif budget == "$5k+":
        message = "С вашим бюджетом мы можем внедрить полное enterprise-решение с продвинутой аналитикой."
    else:
        message = "На основе ваших потребностей наши AI-решения помогут оптимизировать бизнес-процессы."
    return message

async def main():
    global pool
    pool = await create_pool()
    await init_db(pool)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())