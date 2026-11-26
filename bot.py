from flask import Flask, jsonify, render_template_string, request
import re

app = Flask(__name__)

PAGE = r'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>TeenAware — Teen Awareness Chatbot</title>
  <style>
    :root { --navy:#10233f; --blue:#1d70b7; --mint:#dff5ee; --coral:#ff7a66; --cream:#fffaf2; --text:#17324d; }
    * { box-sizing:border-box; }
    body { margin:0; font-family:Segoe UI, Arial, sans-serif; background:linear-gradient(135deg,#eef8ff,#f9f4e8); color:var(--text); }
    .shell { max-width:1000px; min-height:100vh; margin:auto; display:grid; grid-template-columns:300px 1fr; }
    aside { background:var(--navy); color:white; padding:32px 24px; }
    aside h1 { margin:8px 0 6px; font-size:26px; }
    aside p { color:#bed4e8; line-height:1.6; }
    .logo { width:58px; height:58px; border-radius:18px; background:var(--coral); display:grid; place-items:center; font-size:30px; }
    .topic { width:100%; border:0; border-radius:12px; background:#183653; color:white; padding:12px; margin:7px 0; text-align:left; cursor:pointer; }
    .topic:hover { background:#22496b; }
    main { min-height:100vh; display:flex; flex-direction:column; background:rgba(255,255,255,.72); }
    header { height:78px; display:flex; align-items:center; justify-content:space-between; padding:0 28px; border-bottom:1px solid #dde7ef; }
    header strong { font-size:20px; }
    .status { color:#2b7a55; font-size:13px; }
    .language { border:1px solid #bdd0df; background:white; border-radius:999px; padding:7px 12px; cursor:pointer; color:var(--text); }
    #messages { flex:1; overflow:auto; padding:24px 28px; }
    .message { max-width:78%; padding:13px 16px; border-radius:16px; line-height:1.55; margin:10px 0; white-space:pre-wrap; }
    .bot { background:#edf4fa; border-bottom-left-radius:4px; }
    .user { margin-left:auto; background:var(--navy); color:white; border-bottom-right-radius:4px; }
    form { display:flex; gap:10px; padding:18px 28px 24px; border-top:1px solid #dde7ef; }
    input { flex:1; border:1px solid #c7d7e4; border-radius:14px; padding:14px 16px; font-size:16px; outline:none; }
    input:focus { border-color:var(--blue); box-shadow:0 0 0 3px #d5e9fa; }
    button.send { border:0; border-radius:14px; background:var(--coral); color:white; width:54px; cursor:pointer; font-size:18px; }
    @media(max-width:720px) { .shell { display:block; } aside { min-height:auto; padding:18px; } aside p { display:none; } .topic { display:none; } main { min-height:calc(100vh - 94px); } #messages { height:calc(100vh - 270px); } }
  </style>
</head>
<body>
  <div class="shell">
    <aside>
      <div class="logo">🌱</div>
      <h1>TeenAware</h1>
      <p>Islamic values + public awareness for a healthier, safer teenage life.</p>
      <button class="topic" onclick="ask('mental health')">💚 Mental wellbeing</button>
      <button class="topic" onclick="ask('bullying')">🛡️ Bullying</button>
      <button class="topic" onclick="ask('online safety')">📱 Online safety</button>
      <button class="topic" onclick="ask('prayer')">🕌 Islamic guidance</button>
      <button class="topic" onclick="ask('study')">📚 Study stress</button>
    </aside>
    <main>
      <header>
        <div><strong id="title">Teen Awareness Assistant</strong><br><span class="status">● Ready to help</span></div>
        <button class="language" id="language" onclick="toggleLanguage()">اردو</button>
      </header>
      <div id="messages"><div class="message bot" id="welcome">Assalamu Alaikum! I’m here to help with studies, wellbeing, online safety, and Islamic awareness. What would you like to talk about?</div></div>
      <form id="form"><input id="input" autocomplete="off" placeholder="Type your message..." aria-label="Message"><button class="send" aria-label="Send">➤</button></form>
    </main>
  </div>
<script>
let lang = 'en';
const form = document.getElementById('form');
const input = document.getElementById('input');
const messages = document.getElementById('messages');
function add(text, type) { const div=document.createElement('div'); div.className='message '+type; div.textContent=text; messages.appendChild(div); messages.scrollTop=messages.scrollHeight; }
async function ask(text) { input.value=text; form.requestSubmit(); }
form.addEventListener('submit', async (event) => { event.preventDefault(); const text=input.value.trim(); if(!text)return; add(text,'user'); input.value=''; try { const response=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text,language:lang})}); const data=await response.json(); add(data.reply,'bot'); } catch(e) { add(lang==='en'?'The chatbot could not respond. Please try again.':'چیٹ بوٹ جواب نہیں دے سکا۔ دوبارہ کوشش کریں۔','bot'); } });
function toggleLanguage() { lang=lang==='en'?'ur':'en'; document.getElementById('language').textContent=lang==='en'?'اردو':'English'; document.getElementById('title').textContent=lang==='en'?'Teen Awareness Assistant':'ٹین ایوارینس اسسٹنٹ'; input.placeholder=lang==='en'?'Type your message...':'اپنا پیغام لکھیں...'; document.getElementById('welcome').textContent=lang==='en'?'Assalamu Alaikum! I’m here to help with studies, wellbeing, online safety, and Islamic awareness. What would you like to talk about?':'السلام علیکم! میں مطالعہ، ذاتی صحت، آن لائن تحفظ اور اسلامی شعور میں آپ کی مدد کے لیے موجود ہوں۔ آپ کس موضوع پر بات کرنا چاہتے ہیں؟'; }
</script>
</body>
</html>'''


def normalize(text):
    return re.sub(r"[^\w\s]", " ", text.lower())


def get_reply(message, language="en"):
    text = normalize(message)

    emergency_words = ("suicide", "kill myself", "hurt myself", "end my life", "خودکشی", "جان لیوا", "خود کو")
    if any(word in text for word in emergency_words):
        if language == "ur":
            return ("آپ اکیلے نہیں ہیں۔ فوری طور پر کسی قابلِ اعتماد بالغ، والدین، استاد یا مقامی ہنگامی مدد کو بتائیں۔ "
                    "اگر آپ فوری خطرے میں ہیں تو مقامی ہنگامی نمبر پر کال کریں یا کسی سے آپ کے ساتھ رہنے کو کہیں۔")
        return ("You are not alone. Tell a trusted adult, parent, teacher, or local emergency support person immediately. "
                "If you may act on this or are in immediate danger, call local emergency services or stay with someone who can help.")

    islamic_words = ("islam", "islamic", "muslim", "prayer", "pray", "salah", "quran", "dua", "ہمار", "اسلام", "نماز", "قرآن", "دعاء")
    mental_words = ("sad", "depress", "anxiety", "worried", "stress", "lonely", "غصہ", "اداس", "پریشان", "تنہائی")
    bullying_words = ("bully", "bullying", "harass", "cyberbully", "چھڑ", "بدمعاش", "زور")
    online_words = ("social media", "online", "internet", "password", "stranger", "privacy", "آن لائن", "انٹرنیٹ", "پاسورڈ", "رازداری")
    study_words = ("study", "exam", "homework", "school", "focus", "پڑھ", "امتحان", "اسکول", "توجہ")
    friendship_words = ("friend", "friends", "relationship", "دوست", "دوستی", "رشتہ")

    if any(word in text for word in islamic_words):
        if language == "ur":
            return ("اسلامی شعور کا مقصد ہماری زندگی کو مقصد، اخلاص اور اخلاق سے مضبوط بنانا ہے۔\n"
                    "1) نماز اور ذکر کو روزانہ معمول بنائیں۔\n"
                    "2) والدین، اساتذہ اور دوسروں کے ساتھ احترام سے پیش آئیں۔\n"
                    "3) چھوٹے نیکی کے کام سے آغاز کریں۔\n"
                    "کسی شرعی مسئلے کے لیے قابلِ اعتماد عالم یا Imam سے رہنمائی لیں۔")
        return ("Islamic awareness means living with purpose, sincerity, and good character.\n"
                "1) Build a consistent prayer and dhikr routine.\n"
                "2) Treat parents, teachers, and others respectfully.\n"
                "3) Start with small, sincere good deeds.\n"
                "For personal religious rulings, ask a trusted scholar or local imam.")

    if any(word in text for word in study_words):
        if language == "ur":
            return ("مطالعہ آسان بنانے کے لیے: 25 منٹ پڑھیں، 5 منٹ آرام کریں، ایک وقت میں ایک کام کریں، اور ہر ہفتے sleep schedule رکھیں۔ پہلے مشکل topic کو چھوٹے حصوں میں تقسیم کریں۔")
        return ("Make studying manageable: 25 minutes of focused work, 5 minutes of rest, one task at a time. Divide difficult topics into small goals and protect a consistent sleep schedule.")

    if any(word in text for word in mental_words):
        if language == "ur":
            return ("اپنی feelings کو محسوس کرنا غلط نہیں۔ پہلے 5 گہری سانسیں لیں، پانی پیئیں، اور خود کو تھوڑا وقت دیں۔ "
                    "کسی قابلِ اعتماد بالغ، دوست یا کونسلر سے بات کریں۔ اگر احساسات کئی دن رہیں، خود کو خطرہ محسوس ہو، یا زندگی کی صلاحیت متاثر ہو—فوری مدد طلب کریں۔")
        return ("It is okay to feel sad or overwhelmed. Try slow breathing, drink water, move to a quiet place, and write down what you feel. "
                "Talk to a trusted adult, counselor, or friend. If feelings last for weeks, affect daily life, or feel unsafe, seek professional help promptly.")

    if any(word in text for word in bullying_words):
        if language == "ur":
            return ("بدسلوکی میں दोष victim کا نہیں ہوتا۔ ثبوت محفوظ کریں، blocks/report کریں، کسی پرتنہا سامنا نہ کریں، اور اس بات کو والدین، استاد یا اسکول کے محفوظ contact پر فوراً بتائیں۔")
        return ("Bullying is never the victim’s fault. Save evidence, block and report the bully, avoid meeting alone, and tell a parent, teacher, or school safeguarding contact immediately.")

    if any(word in text for word in online_words):
        if language == "ur":
            return ("آن لائن محفوظ رہیں: strong منفرد پاسورڈ استعمال کریں، 2-step verification لگائیں، location/sensitive معلومات strangers کو نہ دیں، اور suspicious links/messages کھولنے سے پہلے verify کریں۔")
        return ("Stay safe online: use a strong unique password, enable two-step verification, avoid sharing location or sensitive details with strangers, and verify suspicious links before opening them.")

    if any(word in text for word in friendship_words):
        if language == "ur":
            return ("اچھا دوست عزت، boundaries اور honesty کو قدر دیتا ہے۔ کسی بھی pressure، secrets، dangerous plans یا harmful content کو ماننے کی ضرورت نہیں۔ مناسب طور پر نہ کہنا سیکھیں اور اعتماد کے قابل بالغ سے مشورہ کریں۔")
        return ("A healthy friendship includes respect, boundaries, and honesty. You do not owe anyone secrecy or agreement with harmful or unsafe plans. Practice saying no and speak with a trusted adult when needed.")

    if any(word in text for word in ("hello", "hi", "hey", "assalam", "السلام", "ہیلو", "سلام")):
        if language == "ur":
            return "وعلیکم السلام! میں یہاں مطالعہ، دوست، ذہنی صحت، آن لائن تحفظ یا اسلامی شعور کے بارے میں آپ کی مدد کے لیے ہوں۔"
        return "Assalamu Alaikum! I can help with study stress, friendships, mental wellbeing, online safety, or Islamic awareness."

    if language == "ur":
        return ("میں آپ کی مدد کرنا چاہتا ہوں۔ ذرا مزید واضح کریں کہ مسئلہ کتنا بڑا ہے، کیا ہوا، اور کیا مدد چاہیے؟ "
                "آپ مطالعہ، دوستوں، ذہنی صحت، بدسلوکی، آن لائن تحفظ یا اسلامی اخلاق میں سے کوئی موضوع چن سکتے ہیں۔")
    return ("I want to help. Could you tell me a little more: what happened, how long it has been affecting you, and what support you need? "
            "You can ask about study stress, friendships, mental wellbeing, bullying, online safety, or Islamic values.")


@app.route("/")
def index():
    return render_template_string(PAGE)


@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()[:1000]
    language = "ur" if data.get("language") == "ur" else "en"
    if not message:
        return jsonify({"reply": "Please type a message. / براہ کرم پیغام لکھیں۔"})
    return jsonify({"reply": get_reply(message, language)})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)

