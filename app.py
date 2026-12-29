import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from google import genai
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

load_dotenv()

app = FastAPI(
    title="RevMithra Revenue AI",
    description="Telugu-first Revenue Department Assistant",
    version="1.0"
)
app.mount("/static", StaticFiles(directory="."), name="static")

# Allow local frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:5501",
        "http://localhost:5501"
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"]
)

# Optional Gemini AI
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key) if api_key else None

DISCLAIMER = (
    "This is general guidance, not an official decision. "
    "Verify current requirements with the authorized Revenue office."
)

TELUGU_DISCLAIMER = (
    "ఇది సాధారణ మార్గదర్శకం మాత్రమే. "
    "ప్రస్తుత నిబంధనలను సంబంధిత అధికారులతో ధృవీకరించండి."
)

# =====================================================
# ALL EIGHT REVENUE SERVICE MODULES
# =====================================================

SERVICES = {
    "land_records": {
        "id": 1,
        "name": "Land Records & Survey Information",
        "keywords": [
            "adangal", "1b", "1-b", "survey",
            "land record", "survey number"
        ],
        "english": (
            "Adangal generally describes land-related details, "
            "while 1-B is associated with record-of-rights information. "
            "Please tell me whether you need to understand an "
            "existing record, locate a survey reference, or clarify "
            "a survey-related issue."
        ),
        "telugu": (
            "అడంగల్ సాధారణంగా భూమికి సంబంధించిన వివరాలను, "
            "1-బి హక్కుల రికార్డుకు సంబంధించిన సమాచారాన్ని "
            "తెలియజేస్తాయి. మీకు భూ రికార్డు గురించి తెలుసుకోవాలా, "
            "సర్వే వివరాలు కావాలా, లేక రికార్డులో సమస్య ఉందా?"
        ),
        "questions": [
            "Which land record do you need?",
            "Do you already have a survey number?"
        ]
    },

    "land_corrections": {
        "id": 2,
        "name": "Land Record Corrections & Discrepancies",
        "keywords": [
            "wrong name", "correction", "incorrect",
            "discrepancy", "wrong record", "mismatch"
        ],
        "english": (
            "First identify what is incorrect in the record: "
            "name, extent, survey reference, or another detail. "
            "Compare the relevant records and supporting documents. "
            "The authorized Revenue office must determine the "
            "appropriate correction procedure."
        ),
        "telugu": (
            "ముందుగా భూ రికార్డులో ఏ వివరంలో తప్పు ఉందో "
            "గుర్తించాలి. పేరు, విస్తీర్ణం, సర్వే వివరాలు లేదా "
            "ఇతర సమాచారం తప్పుగా ఉందా? సంబంధిత పత్రాలను "
            "పోల్చి అధికారుల ద్వారా సరిదిద్దే విధానాన్ని తెలుసుకోండి."
        ),
        "questions": [
            "What exactly is incorrect?",
            "Which record contains the discrepancy?"
        ]
    },

    "revenue_certificates": {
        "id": 3,
        "name": "Revenue Certificates",
        "keywords": [
            "certificate", "income", "caste",
            "nativity", "residence"
        ],
        "english": (
            "RevMithra can provide general assistance for income, "
            "caste and nativity certificates. Please specify the "
            "certificate type and whether you are applying for "
            "the first time or seeking renewal. Current eligibility "
            "and document requirements must be officially verified."
        ),
        "telugu": (
            "ఆదాయ, కుల మరియు స్థానికత ధృవీకరణ పత్రాల గురించి "
            "సాధారణ సమాచారం అందించగలను. మీకు ఏ సర్టిఫికేట్ "
            "కావాలి? కొత్తగా దరఖాస్తు చేస్తున్నారా లేదా "
            "రెన్యువల్ కావాలా?"
        ),
        "questions": [
            "Which certificate do you need?",
            "Is it a new application or renewal?"
        ]
    },

    "ownership_inheritance": {
        "id": 4,
        "name": "Land Ownership & Inheritance Guidance",
        "keywords": [
            "inheritance", "ownership", "heir",
            "succession", "mutation", "transfer"
        ],
        "english": (
            "Ownership transfer and inheritance depend on the "
            "facts and applicable procedures. Mutation generally "
            "concerns updating relevant land records following "
            "a recognized change. It should not be treated as "
            "an independent determination of legal ownership. "
            "Please describe the situation without sharing "
            "sensitive personal identifiers."
        ),
        "telugu": (
            "భూమి వారసత్వం మరియు యాజమాన్య బదిలీ సంబంధిత "
            "వివరాలు, వర్తించే నిబంధనలపై ఆధారపడతాయి. "
            "మ్యూటేషన్ అనేది సంబంధిత భూ రికార్డులను "
            "నవీకరించే ప్రక్రియ. మీ పరిస్థితిని వివరించండి."
        ),
        "questions": [
            "Is the issue inheritance or another transfer?",
            "Are you asking about ownership or record update?"
        ]
    },

    "maps_boundaries": {
        "id": 5,
        "name": "Land Maps & Boundary Information",
        "keywords": [
            "map", "boundary", "fmb",
            "measurement", "demarcation"
        ],
        "english": (
            "Land maps can help identify recorded spatial "
            "information. A map alone may not establish an "
            "exact legal boundary. Please specify whether you "
            "need a map explanation, measurement guidance, "
            "or assistance understanding a boundary discrepancy."
        ),
        "telugu": (
            "భూమికి సంబంధించిన మ్యాప్‌లు స్థల వివరాలను "
            "అర్థం చేసుకోవడానికి ఉపయోగపడతాయి. మీకు మ్యాప్ "
            "వివరణ కావాలా, కొలతల సమాచారం కావాలా లేదా "
            "సరిహద్దుల సమస్య ఉందా?"
        ),
        "questions": [
            "Do you need a map or boundary verification?",
            "What issue are you experiencing?"
        ]
    },

    "government_land": {
        "id": 6,
        "name": "Government Land & Land Classification",
        "keywords": [
            "government land", "classification",
            "assigned land", "poramboke",
            "land category"
        ],
        "english": (
            "Land classification describes how land is recorded "
            "or categorized under applicable rules. Do not assume "
            "that a classification alone proves ownership or "
            "permission to use the land. Please explain which "
            "classification or government-land concern you need "
            "help understanding."
        ),
        "telugu": (
            "భూమి వర్గీకరణ అనేది సంబంధిత రికార్డులు మరియు "
            "నిబంధనల ప్రకారం భూమిని ఎలా నమోదు చేశారో "
            "తెలియజేస్తుంది. మీకు ఏ భూమి వర్గీకరణ లేదా "
            "ప్రభుత్వ భూమికి సంబంధించిన సందేహం ఉంది?"
        ),
        "questions": [
            "Which land classification is mentioned?",
            "Do you need an explanation or official verification?"
        ]
    },

    "grievance": {
        "id": 7,
        "name": "Grievance Registration & Resolution",
        "keywords": [
            "grievance", "complaint", "petition",
            "rejected", "problem", "appeal"
        ],
        "english": (
            "I can help organize your grievance into a clear "
            "draft. Please explain what happened, which service "
            "is involved, and what action you are requesting. "
            "I can prepare a petition for your review, but I "
            "cannot register or submit it to the government."
        ),
        "telugu": (
            "మీ సమస్యను స్పష్టమైన ఫిర్యాదు లేదా వినతిపత్రంగా "
            "తయారు చేయడంలో సహాయం చేయగలను. ఏ సేవకు "
            "సంబంధించి సమస్య వచ్చింది? ఏమి జరిగింది? "
            "మీరు ఏ పరిష్కారం కోరుకుంటున్నారు?"
        ),
        "questions": [
            "What happened?",
            "What resolution are you requesting?"
        ]
    },

    "office_guidance": {
        "id": 8,
        "name": "Revenue Office & Citizen Service Guidance",
        "keywords": [
            "office", "meeseva", "mee seva",
            "tahsildar", "where", "service centre"
        ],
        "english": (
            "I can help identify the type of Revenue service "
            "or office that may be relevant to your request. "
            "Tell me the service you need and your district "
            "or mandal if appropriate. Exact office details "
            "and current procedures should be verified through "
            "authorized channels."
        ),
        "telugu": (
            "మీ సమస్యకు సంబంధించిన రెవెన్యూ సేవ లేదా "
            "కార్యాలయం గురించి సాధారణ మార్గదర్శకం "
            "అందించగలను. మీకు ఏ సేవ కావాలో మరియు "
            "అవసరమైతే జిల్లా లేదా మండలం తెలియజేయండి."
        ),
        "questions": [
            "Which service do you need?",
            "Which district or mandal is relevant?"
        ]
    }
}

# =====================================================
# REQUEST MODELS
# =====================================================

class ChatRequest(BaseModel):
    text: str = Field(min_length=1, max_length=3000)
    language: str = "en-IN"
    mode: str = "citizen"
    service: str = "auto"


class AnalysisRequest(BaseModel):
    text: str = Field(min_length=1, max_length=8000)
    language: str = "en-IN"


class PetitionRequest(BaseModel):
    subject: str = Field(min_length=1, max_length=300)
    details: str = Field(min_length=1, max_length=3000)
    office: str = "Concerned Revenue Officer"
    language: str = "en-IN"


class ChecklistRequest(BaseModel):
    service: str


# =====================================================
# SERVICE DETECTION
# =====================================================

def detect_service(text):
    text = text.lower()

    for key, service in SERVICES.items():
        for keyword in service["keywords"]:
            if keyword in text:
                return key

    return None


def is_telugu(language):
    return language.lower().startswith("te")


# =====================================================
# OPTIONAL AI RESPONSE
# =====================================================

def generate_ai_reply(message, service):

    if client is None:
        return None

    prompt = f"""
You are RevMithra, a Telugu-first Revenue Department
assistance prototype.

Selected service:
{service['name']}

Approved general guidance:
{service['english']}

User language:
{message.language}

User mode:
{message.mode}

Citizen message:
{message.text}

Rules:
- Respond in the requested language.
- Use simple, clear language.
- Answer within the selected service.
- Ask relevant follow-up questions.
- Do not invent government rules, fees or documents.
- Do not make legal ownership decisions.
- Do not claim access to government databases.
- Clearly mention uncertainty when necessary.
- Keep the response concise.
- Do not ask for Aadhaar or sensitive identifiers.
"""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return response.text

    except Exception:
        return None


# =====================================================
# HEALTH ENDPOINT
# =====================================================

@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "project": "RevMithra",
        "services": 8
    }


# =====================================================
# LIST ALL EIGHT SERVICES
# =====================================================

@app.get("/services")
def get_services():
    return {
        "services": [
            {
                "id": value["id"],
                "key": key,
                "name": value["name"]
            }
            for key, value in SERVICES.items()
        ]
    }


# =====================================================
# MAIN INTELLIGENT CHAT ENDPOINT
# =====================================================
@app.post("/chat")
def chat(message: ChatRequest):
    # Right-side checklist matching (optional)
    service_key = detect_service(message.text)
    if service_key not in SERVICES:
        service_key = message.service if message.service in SERVICES else None

    lang_instruction = (
        "Reply clearly, helpfully, and naturally in simple Telugu (2-4 sentences). "
        "Do NOT repeat generic greetings."
        if is_telugu(message.language)
        else "Reply clearly, helpfully, and naturally in simple English (2-4 sentences)."
    )

    prompt = (
        "You are RevMithra, a helpful Andhra Pradesh Revenue Department assistant. "
        "Reply in 1-2 short,clear sentences only."
            f"{lang_instruction}\n\n"
        f"User question: {message.text}"
    )

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        reply = response.text.strip()
    except Exception as e:
        print("GEMINI ERROR:", e)
        reply = (
            "క్షమించండి, ప్రస్తుతం సమాధానం పొందడంలో సమస్య వచ్చింది. దయచేసి మళ్ళీ ప్రయత్నించండి."
            if is_telugu(message.language)
            else f"Sorry, couldn't reach AI right now: {e}"
        )

    return {
        "reply": reply,
        "service": service_key,
    }

    service = SERVICES[service_key]

    # Attempt AI-generated response
    ai_reply = generate_ai_reply(message, service)

    if ai_reply:
        reply = ai_reply
        engine = "Gemini AI"
    else:
        # Working fallback without an API key
        if is_telugu(message.language):
            reply = service["telugu"]
        else:
            reply = service["english"]

        engine = "rule-based demo"

    return {
        "reply": reply,
        "service": service["name"],
        "service_key": service_key,
        "mode": message.mode,
        "engine": engine,
        "questions": service["questions"],
        "disclaimer": (
            TELUGU_DISCLAIMER
            if is_telugu(message.language)
            else DISCLAIMER
        ),
        "needs_verification": True
    }


# =====================================================
# DOCUMENT TEXT ANALYSIS
# =====================================================

@app.post("/analyze")
def analyze_notice(document: AnalysisRequest):

    service_key = detect_service(document.text)

    if service_key:
        service = SERVICES[service_key]
        service_name = service["name"]
        guidance = (
            service["telugu"]
            if is_telugu(document.language)
            else service["english"]
        )
    else:
        service_name = "Unidentified Revenue Service"

        if is_telugu(document.language):
            guidance = (
                "ఈ నోటీసులోని ఖచ్చితమైన సమస్యను "
                "నిర్ధారించలేకపోయాను. సంబంధిత అధికారితో "
                "ధృవీకరించండి."
            )
        else:
            guidance = (
                "The relevant issue could not be identified "
                "reliably. Please verify the notice with "
                "the appropriate Revenue authority."
            )

    return {
        "detected_service": service_name,
        "explanation": guidance,
        "engine": "keyword-based text analysis",
        "input_type": "pasted text",
        "needs_verification": True,
        "warning": (
            "This endpoint analyzes text only. "
            "It does not perform image OCR."
        )
    }


# =====================================================
# DOCUMENT READINESS CHECKLIST
# =====================================================

@app.post("/checklist")
def checklist(request: ChecklistRequest):

    if request.service not in SERVICES:
        return {"error": "Invalid service selected"}

    return {
        "service": SERVICES[request.service]["name"],
        "items": [
            "Identify the exact service requested",
            "Describe the issue clearly",
            "Review relevant information",
            "Verify current official requirements",
            "Confirm the next step with the authorized office"
        ],
        "note": (
            "These are general preparation steps, "
            "not an official document list."
        )
    }


# =====================================================
# PETITION GENERATOR
# =====================================================

@app.post("/petition")
def generate_petition(request: PetitionRequest):

    if is_telugu(request.language):

        draft = f"""
కు,
{request.office}

విషయం: {request.subject}

గౌరవనీయులైన అధికారికి,

{request.details}

పై విషయాన్ని పరిశీలించి, సంబంధిత నిబంధనల ప్రకారం
అవసరమైన చర్యలు తీసుకోవలసిందిగా కోరుతున్నాను.

దరఖాస్తుదారు: [పేరు]
తేదీ: [తేదీ]
సంతకం: [సంతకం]
"""

    else:

        draft = f"""
To,
{request.office}

Subject: {request.subject}

Respected Sir/Madam,

I would like to bring the following matter
to your attention:

{request.details}

I kindly request that the matter be reviewed
and appropriate action be taken according
to the applicable procedures.

Applicant: [Name]
Date: [Date]
Signature: [Signature]
"""

    return {
        "draft": draft.strip(),
        "status": "Draft only — not submitted",
        "engine": "template-based generation"
    }
def detect_service(text):

    text = text.lower().strip()

    keywords = {
        "land_corrections": [
            "wrong name", "correction", "discrepancy",
            "incorrect record", "mismatch",
            "పేరు తప్పు", "పేరు తప్పుగా",
            "రికార్డులో తప్పు", "రికార్డు సవరణ",
            "విస్తీర్ణం తప్పు"
        ],

        "revenue_certificates": [
            "income certificate", "caste certificate",
            "nativity certificate", "residence certificate",
            "ఆదాయ ధృవీకరణ", "ఆదాయ ధ్రువీకరణ",
            "కుల ధృవీకరణ", "స్థానికత సర్టిఫికేట్",
            "సర్టిఫికేట్"
        ],

        "ownership_inheritance": [
            "inheritance", "ownership", "mutation",
            "property transfer", "legal heir",
            "వారసత్వం", "మ్యూటేషన్",
            "యాజమాన్యం", "వారసులు"
        ],

        "maps_boundaries": [
            "land map", "boundary", "fmb",
            "survey map", "measurement",
            "భూమి మ్యాప్", "సరిహద్దు",
            "భూమి కొలతలు", "ఎఫ్ ఎం బి"
        ],

        "government_land": [
            "government land", "assigned land",
            "poramboke", "classification",
            "ప్రభుత్వ భూమి", "అసైన్డ్ భూమి",
            "భూమి వర్గీకరణ", "పోరంబోకు"
        ],

        "grievance": [
            "grievance", "complaint",
            "petition", "rejected application",
            "ఫిర్యాదు", "వినతిపత్రం",
            "ఫిర్యాదు నమోదు"
        ],

        "office_guidance": [
            "revenue office", "meeseva",
            "tahsildar", "which office",
            "కార్యాలయం", "మీ సేవ",
            "తహసీల్దార్", "ఏ కార్యాలయం"
        ],

        "land_records": [
            "land records", "land record",
            "survey number", "adangal",
            "1-b", "1b", "survey information",
            "భూమి రికార్డులు", "భూమి రికార్డు",
            "భూ రికార్డులు", "అడంగల్",
            "సర్వే నంబర్", "సర్వే వివరాలు",
            "భూమి వివరాలు"
        ]
    }

    priority = [
        "land_corrections",
        "revenue_certificates",
        "ownership_inheritance",
        "maps_boundaries",
        "government_land",
        "grievance",
        "office_guidance",
        "land_records"
    ]

    for service in priority:
        for keyword in keywords[service]:
            if keyword in text:
                return service

    return None
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from gtts import gTTS
import io

class TTSRequest(BaseModel):
    text: str
    language: str = "te-IN"

@app.post("/tts")
def text_to_speech(req: TTSRequest):
    lang_code = "te" if req.language.startswith("te") else "en"
    tts = gTTS(text=req.text, lang=lang_code, slow=False)
    mp3_fp = io.BytesIO()
    tts.write_to_fp(mp3_fp)
    mp3_fp.seek(0)
    return StreamingResponse(mp3_fp, media_type="audio/mpeg")
