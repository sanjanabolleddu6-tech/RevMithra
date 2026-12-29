// 👉 LATER: When Deekshitha shares her backend URL (local IP or deployed link), replace this line!
const BACKEND_URL = "http://127.0.0.1:8000";

let currentMode = "citizen";
let selectedServiceId = "land_records";
let recognition = null;
let isListening = false;

// All 8 AP Revenue Features
const SERVICES = [
  {
    id: "land_records",
    icon: "📋",
    title: "1. Land Records & Survey",
    te: "భూ రికార్డులు & సర్వే వివరాలు",
    desc: "Adangal, 1-B, passbook & survey number guidance.",
    checklist: [
      "Village, Mandal & District details",
      "Survey Number / Khata Number (if known)",
      "Existing Adangal or 1-B copy",
      "Registered sale deed / link document"
    ]
  },
  {
    id: "land_corrections",
    icon: "✏️",
    title: "2. Corrections & Discrepancies",
    te: "భూ రికార్డు సవరణలు & తప్పులు",
    desc: "Name, extent, or survey mismatch guidance.",
    checklist: [
      "Copy showing the current wrong entry",
      "Supporting proof with correct name/extent",
      "Redacted notice copy (if rejected)",
      "Written grievance details for correction"
    ]
  },
  {
    id: "certificates",
    icon: "📜",
    title: "3. Revenue Certificates",
    te: "ఆదాయ, కుల, నివాస ధృవీకరణ పత్రాలు",
    desc: "Income, Caste, and Nativity certificate readiness.",
    checklist: [
      "Application type (New / Renewal)",
      "Identity & address proof (keep redacted in demo)",
      "Income/salary or supporting declaration proof",
      "Previous certificate copy (for renewal)"
    ]
  },
  {
    id: "ownership",
    icon: "👨‍👩‍👧",
    title: "4. Ownership & Inheritance",
    te: "యాజమాన్యం & వారసత్వ మార్గదర్శకత్వం",
    desc: "Mutation and legal heir process overview.",
    checklist: [
      "Death certificate (for inheritance/mutation)",
      "Family member / legal heir details",
      "Existing land passbook / link document",
      "No-objection / partition note (if applicable)"
    ]
  },
  {
    id: "maps",
    icon: "🗺️",
    title: "5. Land Maps & Boundaries",
    te: "భూమి మ్యాప్స్ & సరిహద్దు వివరాలు",
    desc: "FMB, village map & boundary dispute guidance.",
    checklist: [
      "Survey number & neighboring survey details",
      "FMB / Village map copy (if available)",
      "Date/details of any boundary dispute notice",
      "Request note for official surveyor review"
    ]
  },
  {
    id: "govt_land",
    icon: "🏛️",
    title: "6. Govt Land & Classification",
    te: "ప్రభుత్వ భూమి & వర్గీకరణ",
    desc: "General guidance on land classification & notices.",
    checklist: [
      "Survey number & village name",
      "Copy of any classification/objection notice",
      "Historical ownership / link documents",
      "Supporting revenue records for verification"
    ]
  },
  {
    id: "grievance",
    icon: "📢",
    title: "7. Grievance & Resolution",
    te: "ఫిర్యాదు నమోదు & పరిష్కారం",
    desc: "Draft formal petitions and track next steps.",
    checklist: [
      "Concerned office/designation (e.g., Tahsildar)",
      "Previous application/reference number",
      "Clear summary of the issue & date",
      "Supporting document copies"
    ]
  },
  {
    id: "office_guide",
    icon: "🏢",
    title: "8. Office & Citizen Guidance",
    te: "రెవెన్యూ కార్యాలయ మార్గదర్శకత్వం",
    desc: "Where to go: Sachivalayam, MeeSeva, or MRO.",
    checklist: [
      "Identify service category before visiting",
      "Carry original docs only to official counter",
      "Review generated draft carefully",
      "Confirm fees/timelines at authorized desk"
    ]
  }
];

// Build the 8 Service Cards on page load
function renderServices() {
  const grid = document.getElementById("servicesGrid");
  grid.innerHTML = SERVICES.map(s => `
    <button class="service-card ${s.id === selectedServiceId ? "selected" : ""}" onclick="selectService('${s.id}')">
      <div class="card-icon">${s.icon}</div>
      <h4>${s.title}</h4>
      <p style="color:#0D9488;font-weight:600;margin-bottom:2px;">${s.te}</p>
      <p>${s.desc}</p>
    </button>
  `).join("");
  loadChecklist(selectedServiceId);
}

function selectService(id) {
  selectedServiceId = id;
  renderServices();
  const svc = SERVICES.find(s => s.id === id);
  document.getElementById("petSubject").value = `Request regarding ${svc.title.replace(/^\d+\.\s*/, "")}`;
  addMessage("bot", `Selected: **${svc.title}** (${svc.te}). Check the **Checklist** tab on the right, or ask your question below!`);
}

function setMode(mode) {
  currentMode = mode;
  document.getElementById("citizenModeBtn").classList.toggle("active", mode === "citizen");
  document.getElementById("operatorModeBtn").classList.toggle("active", mode === "operator");
  document.getElementById("chatTitle").textContent =
    mode === "citizen" ? "🎙️ Voice & Chat Assistant (Citizen Mode)" : "🧑‍💼 Structured Workflow (Operator Mode)";
}

function openTab(tabId, btn) {
  document.querySelectorAll(".tab-content").forEach(el => el.classList.remove("active"));
  document.querySelectorAll(".tab-btn").forEach(el => el.classList.remove("active"));
  document.getElementById(tabId).classList.add("active");
  btn.classList.add("active");
}

// Checklist Logic
function loadChecklist(id) {
  const svc = SERVICES.find(s => s.id === id);
  document.getElementById("checklistHeading").textContent = `${svc.icon} ${svc.title}`;
  const list = document.getElementById("checklistItems");
  list.innerHTML = svc.checklist.map((item, idx) => `
    <li>
      <input type="checkbox" id="chk_${idx}" onchange="updateProgress()" />
      <label for="chk_${idx}">${item}</label>
    </li>
  `).join("");
  updateProgress();
}

function updateProgress() {
  const boxes = document.querySelectorAll("#checklistItems input[type='checkbox']");
  const checked = [...boxes].filter(b => b.checked).length;
  document.getElementById("checklistProgress").textContent =
    `Readiness: ${checked} / ${boxes.length} items ready (Demo guidance — verify officially).`;
}

// Smart Local Reply Helper (gives real answers for each question until backend connects)
function getSmartLocalReply(text, lang, serviceId) {
  const q = text.toLowerCase();
  const isTe = lang.startsWith("te");

  if (q.includes("income") || q.includes("ఆదాయం") || q.includes("ఆదాయ")) {
    return isTe
      ? "ఆదాయ ధృవీకరణ పత్రం (Income Certificate) కోసం: కొత్తదా లేక రెన్యువలా అని నిర్ధారించండి. ఆదాయ రుజువు మరియు చిరునామా పత్రాలను Checklist ట్యాబ్‌లో తనిఖీ చేసి, సమీప సచివాలయం/MeeSeva లో దరఖాస్తు చేయండి."
      : "For an Income Certificate: confirm whether it is New or Renewal. Keep income/salary proof and address proof ready (check the Checklist tab), then verify current rules at your nearest Sachivalayam or MeeSeva.";
  }
  if (q.includes("caste") || q.includes("కులం") || q.includes("కుల")) {
    return isTe
      ? "కుల ధృవీకరణ పత్రం (Caste Certificate) కోసం: కుటుంబ పాత కుల ధృవీకరణ పత్రం లేదా స్కూల్ రికార్డు (TC) సిద్ధంగా ఉంచుకుని MeeSeva/సచివాలయంలో దరఖాస్తు చేయండి."
      : "For a Caste Certificate: keep a supporting family certificate or school TC/record ready, and apply via Sachivalayam or MeeSeva after official verification.";
  }
  if (q.includes("adangal") || q.includes("1-b") || q.includes("1b") || q.includes("అడంగల్") || q.includes("సర్వే")) {
    return isTe
      ? "అడంగల్ / 1-B రికార్డుల కోసం మీ గ్రామం, మండలం మరియు సర్వే నంబర్ అవసరం. రికార్డులో తప్పు ఉంటే Notice Explainer లేదా Petition Draft ట్యాబ్ ద్వారా సవరణ దరఖాస్తు సిద్ధం చేయండి."
      : "For Adangal / 1-B land records, you need your Village, Mandal, and Survey Number. If there is a mistake, use the Notice Explainer or Petition Draft tab to prepare a correction draft.";
  }
  if (q.includes("name") || q.includes("wrong") || q.includes("correction") || q.includes("పేరు") || q.includes("తప్పు") || q.includes("సవరణ")) {
    return isTe
      ? "భూ రికార్డులో పేరు/విస్తీర్ణం తప్పు ఉంటే: (1) తప్పు ఉన్న ప్రస్తుత కాపీ, (2) సరైన పేరు ఉన్న రుజువు పత్రం, (3) లింక్ డాక్యుమెంట్ సిద్ధం చేయండి. కుడివైపు Petition Draft ట్యాబ్‌లో వెంటనే దరఖాస్తు డ్రాఫ్ట్ తయారు చేసుకోవచ్చు."
      : "For a name or extent mismatch in land records: keep (1) the current record copy showing the error, (2) proof with the correct name, and (3) supporting link document. Use the Petition Draft tab to generate a formal draft now.";
  }
  if (q.includes("mutation") || q.includes("inheritance") || q.includes("వారసత్వం") || q.includes("యాజమాన్యం")) {
    return isTe
      ? "వారసత్వం / మ్యుటేషన్ కోసం: మరణ ధృవీకరణ పత్రం, కుటుంబ సభ్యుల వివరాలు, మరియు పాత పాస్‌బుక్/లింక్ డాక్యుమెంట్ అవసరం. తదుపరి దశ కోసం తహసీల్దార్ కార్యాలయంలో అధికారిక ధృవీకరణ చేయండి."
      : "For Mutation / Inheritance: keep the death certificate, family/legal heir details, and existing passbook/link document ready. Confirm final steps at the Tahsildar office.";
  }
  if (q.includes("reject") || q.includes("notice") || q.includes("తిరస్క") || q.includes("నోటీసు")) {
    return isTe
      ? "దరఖాస్తు తిరస్కరించబడితే ఆందోళన పడకండి. ఆ నోటీసులోని టెక్స్ట్‌ను కుడివైపు **Notice Explainer** ట్యాబ్‌లో పేస్ట్ చేయండి—మేము దాన్ని సులభమైన తెలుగులో వివరించి, తదుపరి దశ చెబుతాము."
      : "If your application was rejected, paste the redacted notice text into the **Notice Explainer** tab on the right. We will break down the reason in plain language and guide your next step.";
  }
  if (q.includes("map") || q.includes("boundary") || q.includes("మ్యాప్") || q.includes("సరిహద్దు")) {
    return isTe
      ? "భూమి మ్యాప్స్ / సరిహద్దు సమస్యల కోసం సర్వే నంబర్ మరియు FMB / విలేజ్ మ్యాప్ కాపీ అవసరం. అధికారిక సర్వేయర్ పరిశీలన కోసం Petition Draft ట్యాబ్‌లో అభ్యర్థన సిద్ధం చేయండి."
      : "For Land Maps or boundary disputes, keep your Survey Number and FMB/Village Map copy ready. Use the Petition Draft tab to draft a request for official surveyor review.";
  }

  const svc = SERVICES.find(s => s.id === serviceId);
  return isTe
    ? `${svc.te} గురించి మీ ప్రశ్న: "${text}". దయచేసి కుడివైపు ఉన్న Checklist ట్యాబ్‌ను తనిఖీ చేయండి, లేదా నోటీసు వివరణ కోసం Notice Explainer / ఫిర్యాదు కోసం Petition Draft ట్యాబ్ వాడండి.`
    : `Under ${svc.title}, I noted: "${text}". Check the Checklist tab on the right for required items, or use Notice Explainer / Petition Draft for your next step.`;
}

// Chat Logic (Connects to Deekshitha's Backend + Smart Local Replies)
async function sendMessage() {
  const input = document.getElementById("userInput");
  const text = input.value.trim();
  const lang = document.getElementById("languageSelect").value;
  if (!text) return;

  addMessage("user", text);
  input.value = "";

  try {
    const res = await fetch(`${BACKEND_URL}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, language: lang, mode: currentMode, service: selectedServiceId })
    });
    if (!res.ok) throw new Error("Backend not reachable");
    const data = await res.json();
    document.getElementById("backendStatus").textContent = "🟢 Connected to Live Backend";
    addMessage("bot", data.reply || "Received response from backend.", true);
  } catch (err) {
    const smartReply = getSmartLocalReply(text, lang, selectedServiceId);
    addMessage("bot", smartReply, true);
  }
}

function addMessage(sender, text, enableSpeak = false) {
  const box = document.getElementById("chatBox");
  const div = document.createElement("div");
  div.className = `msg ${sender}`;
  const cleanText = text.replace(/\*\*/g, "");
  div.innerHTML = `<strong>${sender === "bot" ? "RevMithra" : "You"}:</strong> ${cleanText}`;
  if (sender === "bot" && enableSpeak) {
    const btn = document.createElement("button");
    btn.className = "speak-btn";
    btn.textContent = "🔊 Listen";
    btn.onclick = () => speakText(cleanText);
    div.appendChild(btn);
  }
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function clearChat() {
  document.getElementById("chatBox").innerHTML = "";
}
// Voice Input (Web Speech API - STT) — Live text inside the box!
function toggleVoiceInput() {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  const status = document.getElementById("voiceStatus");
  const micBtn = document.getElementById("micBtn");
  const inputBox = document.getElementById("userInput");

  if (!SpeechRecognition) {
    status.textContent = "Voice recognition not supported here. Please use Google Chrome or type manually.";
    return;
  }

  if (isListening && recognition) {
    recognition.stop();
    return;
  }

  recognition = new SpeechRecognition();
  recognition.lang = document.getElementById("languageSelect").value;
  recognition.continuous = false;
  recognition.interimResults = true; // Shows words LIVE while you speak!

  recognition.onstart = () => {
    isListening = true;
    micBtn.classList.add("listening");
    status.textContent = `Listening in ${recognition.lang}... Speak clearly now.`;
  };

  recognition.onresult = (e) => {
    let liveText = "";
    for (let i = 0; i < e.results.length; i++) {
      liveText += e.results[i][0].transcript;
    }
    inputBox.value = liveText;
    status.textContent = `Heard: "${liveText}" — Click Send when ready!`;
  };

  recognition.onerror = (e) => {
    status.textContent = `Mic issue (${e.error}). Speak louder, check Windows mic, or switch to English.`;
  };

  recognition.onend = () => {
    isListening = false;
    micBtn.classList.remove("listening");
    if (!inputBox.value.trim()) {
      status.textContent = "No speech heard. Try speaking closer to the laptop mic.";
    }
  };

  recognition.start();
}
// Voice Output — Plays online Telugu voice directly (no backend needed!)
async function speakText(text) {
  const lang = document.getElementById("languageSelect").value;
  try {
    const res = await fetch("http://revmithra.onrender.com/tts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, language: lang })
    });
    if (!res.ok) throw new Error("Backend not running");
    const blob = await res.blob();
    const audio = new Audio(URL.createObjectURL(blob));
    audio.play();
  } catch (err) {
    alert("Start your backend first: run  python -m uvicorn main:app --reload  in VS Code Terminal.");
  }
}
// Notice Explainer (Local Redaction + Plain Explanation)
function analyzeNotice() {
  const raw = document.getElementById("noticeInput").value.trim();
  const box = document.getElementById("noticeResult");
  if (!raw) {
    box.textContent = "Please paste a fictional or redacted notice text first.";
    box.classList.remove("hidden");
    return;
  }
  // Basic privacy masking for safety demo
  const redacted = raw.replace(/\b\d{4}\s?\d{4}\s?\d{4}\b/g, "[ID Redacted]").replace(/\b\d{10}\b/g, "[Phone Redacted]");
  const lang = document.getElementById("languageSelect").value;

  const summary = lang.startsWith("te")
    ? `📄 నోటీసు విశ్లేషణ (టెక్స్ట్ మోడ్):\n• గమనించిన అంశం: "${redacted.slice(0, 140)}..."\n• సూచన: ఈ నోటీసులో పేర్కొన్న తప్పు/మిస్సింగ్ పత్రాలను Checklist ట్యాబ్‌లో తనిఖీ చేసి, Petition Draft సిద్ధం చేయండి.\n• గమనిక: చివరి నిర్ధారణ కోసం తహసీల్దార్ / MeeSeva అధికారులను సంప్రదించండి.`
    : `📄 Notice Analysis (Text Mode):\n• Redacted Input: "${redacted.slice(0, 140)}..."\n• Plain Next Step: Check the matching items in the Checklist tab, prepare missing supporting proof, and generate a formal review draft in the Petition Draft tab.\n• Reminder: Always verify final requirements with official AP Revenue authorities.`;

  box.textContent = summary;
  box.classList.remove("hidden");
}

// Petition Draft Generator
function generatePetition() {
  const office = document.getElementById("petOffice").value.trim() || "[Concerned Office / Tahsildar]";
  const subject = document.getElementById("petSubject").value.trim() || "[Subject of Revenue Grievance]";
  const details = document.getElementById("petDetails").value.trim() || "[Briefly describe your issue here]";

  const draft = `To,\n${office},\n[Mandal / District], Andhra Pradesh.\n\nSubject: ${subject}\n\nRespected Sir/Madam,\n\nI respectfully submit this draft petition regarding the following revenue-service issue:\n\n"${details}"\n\nI request you to kindly review the attached supporting documents and guide/process the necessary verification as per official procedure.\n\nThank you.\n\nSincerely,\n[Applicant Name]\n[Mobile Number]\nDate: [DD/MM/YYYY]\n\n---\nDRAFT ONLY: Generated by RevMithra for human review. Not an official government submission.`;

  const res = document.getElementById("petitionResult");
  res.textContent = draft;
  res.classList.remove("hidden");
  document.getElementById("copyPetitionBtn").classList.remove("hidden");
}

function copyPetition() {
  const text = document.getElementById("petitionResult").textContent;
  navigator.clipboard.writeText(text);
  alert("Petition draft copied! You can paste it into Word or Google Docs.");
}

// Initialize
renderServices();
