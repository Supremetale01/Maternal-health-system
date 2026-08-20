from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from backend.services.auth import get_current_user
from backend.services.ai_service import chat_with_claude, chat_with_gemini

router = APIRouter()
templates = Jinja2Templates(directory="frontend/templates")

# Static articles
ARTICLES = [
    {
        "id": 1,
        "category": "Nutrition",
        "title": "Iron-Rich Nigerian Foods for Pregnancy",
        "summary": "Prevent anaemia with locally available foods like ofe onugbu, ugwu, and liver.",
        "content": """Iron deficiency anaemia is common in pregnancy and can cause fatigue, weakness, and complications for both mother and baby. The good news: Nigeria has many iron-rich foods you can eat daily.

**Top iron-rich foods to include:**
- **Ugwu (fluted pumpkin leaves)** — one of the richest plant sources of iron. Use in soups, stews, or blend into smoothies
- **Liver (beef or chicken)** — excellent source of heme iron, which your body absorbs easily. Eat 1–2 times a week
- **Ofe onugbu (bitter leaf soup)** — traditionally made with meat and stockfish, both good iron sources
- **Beans and lentils** — black-eyed beans (ewa), cowpeas, and brown beans are affordable and iron-rich
- **Dried fish and crayfish** — common in Nigerian cooking and add iron to any dish

**Boost absorption:** Eat these foods with vitamin C sources (tomatoes, oranges, garden egg) to help your body absorb iron better. Avoid drinking tea or coffee immediately after iron-rich meals as they reduce absorption.

**Signs you may be low on iron:** Unusual tiredness, pale skin inside the eyelids, shortness of breath, dizziness. Speak to your midwife or doctor if you notice these.""",
        "tag": "nutrition"
    },
    {
        "id": 2,
        "category": "Nutrition",
        "title": "Folic Acid: Why It Matters in Early Pregnancy",
        "summary": "The first 12 weeks are critical. Learn which foods provide folic acid and why supplements help.",
        "content": """Folic acid (vitamin B9) is essential in the first 12 weeks of pregnancy for the development of your baby's brain and spinal cord. A deficiency can cause neural tube defects like spina bifida.

**When to start:** Ideally begin folic acid supplementation before conception and continue through the first trimester. Your doctor or midwife can prescribe this.

**Nigerian foods rich in folate:**
- **Ugwu and spinach** — excellent natural folate sources
- **Beans and groundnuts** — affordable and nutritious
- **Eggs** — versatile and widely available
- **Avocado** — increasingly common in Nigerian markets
- **Liver** — rich in folate but avoid eating it more than twice a week due to high vitamin A

**Note:** Folate from food alone is often not enough during pregnancy. Most healthcare providers recommend a daily folic acid supplement of at least 400mcg. Ask your antenatal clinic about this.""",
        "tag": "nutrition"
    },
    {
        "id": 3,
        "category": "Wellness",
        "title": "Safe Exercise During Pregnancy",
        "summary": "Staying active is good for you and your baby. Here is what is safe and what to avoid.",
        "content": """Gentle exercise during a healthy pregnancy improves mood, reduces back pain, prepares your body for labour, and helps with healthy weight gain.

**Safe exercises:**
- **Walking** — 20–30 minutes daily is ideal and requires no equipment
- **Swimming** — excellent for reducing joint pressure as your bump grows
- **Prenatal yoga** — improves flexibility, breathing, and reduces stress
- **Light stretching** — relieves back pain and improves circulation

**What to avoid:**
- Contact sports or activities with fall risk
- Lying flat on your back after 16 weeks (compresses a major blood vessel)
- Intense abdominal exercises
- Exercising in extreme heat or without water

**Listen to your body:** Stop immediately and rest if you feel dizzy, short of breath, have pain, or notice vaginal bleeding. Always inform your healthcare provider before starting any new exercise during pregnancy.

**Pelvic floor exercises (Kegels):** These are highly recommended throughout pregnancy and postpartum. Squeeze the muscles you would use to stop urinating, hold for 5 seconds, and release. Repeat 10 times, 3 times daily.""",
        "tag": "wellness"
    },
    {
        "id": 4,
        "category": "Wellness",
        "title": "Managing Pregnancy Discomforts",
        "summary": "Practical tips for nausea, back pain, swelling, and heartburn — all common in pregnancy.",
        "content": """Many discomforts in pregnancy are normal and manageable. Here are practical tips for the most common ones.

**Morning sickness (nausea):**
- Eat small, frequent meals rather than 3 large ones
- Keep plain biscuits or bread by your bed and eat before getting up
- Ginger tea or ginger sweets can help settle the stomach
- Avoid strong smells and fatty/spicy foods if they trigger nausea
- Stay hydrated — sip water throughout the day

**Back pain:**
- Wear flat, supportive shoes
- Sleep on your side with a pillow between your knees
- Avoid lifting heavy objects
- Gentle stretching and prenatal yoga help
- A warm (not hot) compress on the lower back provides relief

**Heartburn:**
- Eat smaller meals and avoid lying down right after eating
- Avoid citrus, spicy food, and carbonated drinks
- Sleep with your head slightly elevated
- Ask your doctor about safe antacids

**Swollen feet and ankles:**
- Elevate your feet when resting
- Avoid standing for long periods
- Drink plenty of water — dehydration worsens swelling
- Light walking improves circulation

**When to worry:** If swelling is sudden, severe, or accompanied by headache or visual changes, see a doctor immediately — this may be a sign of preeclampsia.""",
        "tag": "wellness"
    },
    {
        "id": 5,
        "category": "Postpartum",
        "title": "Recovery After a Caesarean Section",
        "summary": "What to expect after a C-section and how to care for your wound at home.",
        "content": """A caesarean section (C-section) is major surgery, and your body needs time and care to heal. Most women need 6–8 weeks for full recovery.

**The first few days:**
- You will likely stay in hospital for 3–5 days
- Pain is normal and should be managed with medication prescribed by your doctor — do not skip doses
- Get up and walk slowly as soon as your medical team advises; it prevents blood clots
- Support your wound with a pillow when coughing, sneezing or laughing

**Wound care at home:**
- Keep the wound clean and dry
- Gently wash with clean water and mild soap, then pat dry
- Do not apply local remedies, ointments, or cover with fabric unless directed
- Watch for signs of infection: redness, swelling, pus, foul smell, wound opening, or fever above 38°C

**Activity restrictions:**
- Avoid driving for at least 6 weeks
- Do not lift anything heavier than your baby for the first 6 weeks
- Avoid strenuous housework — ask for help
- No sex until after your 6-week postnatal check

**Emotional recovery:** Recovering from a C-section while caring for a newborn is hard. It is normal to feel overwhelmed. Speak to your partner, family, or midwife about how you feel. Postnatal depression can affect any mother regardless of birth type.""",
        "tag": "postpartum"
    },
    {
        "id": 6,
        "category": "Postpartum",
        "title": "Breastfeeding: Getting Started",
        "summary": "The first days of breastfeeding can be challenging. Here is a guide to latching, supply, and common problems.",
        "content": """Breastfeeding is one of the most beneficial things you can do for your baby, but it takes practice and support. Many mothers find the first 2 weeks the hardest.

**Getting a good latch:**
- Hold your baby so their nose is level with your nipple
- Wait for a wide open mouth, then bring baby to the breast (not breast to baby)
- Their lips should be flanged outward and their chin touching your breast
- A good latch should not be painful — if it hurts, gently break the latch with a clean finger and try again

**Feeding frequency:**
- Newborns need 8–12 feeds in 24 hours
- Feed on demand — watch for hunger cues: rooting, sucking fists, turning head
- Do not wait until the baby is crying hard, as it makes latching harder

**Building milk supply:**
- The more you breastfeed, the more milk you produce
- Staying well hydrated and eating enough is important
- Nigerian soups like pepper soup and ofe akwu (palm nut soup) are traditionally associated with milk production

**Common problems:**
- **Sore nipples:** Usually improve with better latch. Air-dry nipples after feeding
- **Engorgement:** Feed frequently or express milk. Warm compress before feeding helps
- **Blocked ducts:** Massage gently, feed often, warm compress
- **Mastitis (infection):** Fever, red painful area on breast — see a doctor, continue breastfeeding

**When to seek help:** If your baby is not gaining weight, has fewer than 6 wet nappies a day by day 5, or you are in significant pain, speak to a lactation consultant or midwife.""",
        "tag": "postpartum"
    },
    {
        "id": 7,
        "category": "Mental Health",
        "title": "Postnatal Depression: You Are Not Alone",
        "summary": "PND is common and treatable. Learn the signs, and how to seek help in Nigeria.",
        "content": """Postnatal depression (PND) affects up to 1 in 5 new mothers, including in Nigeria. It is not a sign of weakness or failure as a mother — it is a medical condition that responds well to treatment.

**Baby blues vs postnatal depression:**
- **Baby blues** are very common in the first 1–2 weeks. You may feel tearful, anxious, and overwhelmed. This usually passes on its own.
- **Postnatal depression** lasts longer, is more intense, and needs support and treatment.

**Signs of PND:**
- Persistent low mood, sadness, or emptiness
- Feeling unable to bond with your baby
- Crying a lot without a clear reason
- Feeling worthless, guilty, or like a bad mother
- Withdrawing from family and friends
- Difficulty sleeping even when the baby sleeps
- Loss of appetite or overeating
- Anxiety attacks or constant worry
- In severe cases: thoughts of harming yourself or your baby

**What to do:**
- Talk to someone you trust — your partner, mother, or close friend
- Visit your doctor or midwife and be honest about how you feel
- Treatment options include counselling, support groups, and in some cases medication — all compatible with breastfeeding

**Remember:** Seeking help is an act of love for your baby. A mother who is well is better able to care for her child. You deserve support.""",
        "tag": "mental-health"
    },
]


@router.get("/wellness")
async def wellness_page(request: Request, user=Depends(get_current_user)):
    return templates.TemplateResponse("wellness.html", {
        "request": request,
        "user": user,
        "articles": ARTICLES
    })


@router.post("/wellness/personalized-tips")
async def get_personalized_tips(request: Request, user=Depends(get_current_user)):
    form = await request.form()
    provider = form.get("provider", "claude")

    # Build personalized prompt
    if user.is_postpartum == "yes":
        stage = f"postpartum (birth method: {user.birth_method or 'not specified'})"
    else:
        week = user.pregnancy_week or "unknown number of"
        stage = f"{week} weeks pregnant"

    conditions = user.pre_existing_conditions or "none reported"

    prompt = f"""Generate personalized maternal health and nutrition tips for a Nigerian mother who is currently {stage}. 
Age: {user.age}. Pre-existing conditions: {conditions}.

Please provide:
1. 3 specific nutrition tips appropriate for her current stage, using Nigerian foods where possible
2. 2 wellness or self-care tips suited to her stage
3. 1 important health reminder or thing to watch for at this stage

Keep the tone warm, practical, and culturally relevant to Nigeria. Use clear headings for each section."""

    messages = [{"role": "user", "content": prompt}]

    if provider == "gemini":
        tips = await chat_with_gemini(messages, "")
    else:
        tips = await chat_with_claude(messages, "")

    return JSONResponse({"tips": tips})
