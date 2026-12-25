"""Words the normaliser needs in each language. Add a language by adding a Lang entry."""
from __future__ import annotations

from dataclasses import dataclass, field

# 0-99 are irregular in Hindi, so they are listed. Order matters: index = value.
HINDI_0_99 = """शून्य एक दो तीन चार पाँच छह सात आठ नौ
दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस
बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस
तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस
चालीस इकतालीस बयालीस तैंतालीस चौवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास
पचास इक्यावन बावन तिरेपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ
साठ इकसठ बासठ तिरेसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर
सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी
अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी
नब्बे इक्यानवे बानवे तिरानवे चौरानवे पंचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे""".split()


@dataclass(frozen=True)
class Lang:
    code: str
    name: str
    native: str
    script: str
    crore: str
    lakh: str
    thousand: str
    rupee: str            # after 1
    rupees: str
    paise: str
    dollars: str
    percent: str
    point: str
    and_: str
    to: str               # "10-12"; empty = just a pause
    minus: str
    plus: str
    am: str
    pm: str
    oclock: str           # after a whole hour
    hour: str             # between hour and minutes; may be empty
    minute: str
    months: tuple[str, ...]
    digits: tuple[str, ...]
    abbreviations: dict[str, str] = field(default_factory=dict)


def _w(s: str) -> tuple[str, ...]:
    return tuple(s.split())


LANGS: dict[str, Lang] = {l.code: l for l in [
    Lang("hi", "Hindi", "हिन्दी", "Deva", "करोड़", "लाख", "हज़ार", "रुपया", "रुपये", "पैसे", "डॉलर", "प्रतिशत",
         "दशमलव", "और", "से", "माइनस", "प्लस", "सुबह", "शाम", "बजे", "बजकर", "मिनट",
         _w("जनवरी फ़रवरी मार्च अप्रैल मई जून जुलाई अगस्त सितंबर अक्टूबर नवंबर दिसंबर"),
         tuple(HINDI_0_99[:10]),
         {"डॉ.": "डॉक्टर", "डॉ॰": "डॉक्टर", "श्री.": "श्री", "रु.": "रुपये", "रू.": "रुपये", "कि.मी.": "किलोमीटर",
          "किमी": "किलोमीटर", "कि.ग्रा.": "किलोग्राम", "प्रो.": "प्रोफ़ेसर", "पं.": "पंडित", "सं.": "संख्या"}),
    Lang("mr", "Marathi", "मराठी", "Deva", "कोटी", "लाख", "हजार", "रुपया", "रुपये", "पैसे", "डॉलर", "टक्के",
         "दशांश", "आणि", "ते", "उणे", "अधिक", "सकाळी", "संध्याकाळी", "वाजता", "वाजून", "मिनिटे",
         _w("जानेवारी फेब्रुवारी मार्च एप्रिल मे जून जुलै ऑगस्ट सप्टेंबर ऑक्टोबर नोव्हेंबर डिसेंबर"),
         _w("शून्य एक दोन तीन चार पाच सहा सात आठ नऊ"), {"डॉ.": "डॉक्टर", "रु.": "रुपये", "प्रा.": "प्राध्यापक"}),
    Lang("gu", "Gujarati", "ગુજરાતી", "Gujr", "કરોડ", "લાખ", "હજાર", "રૂપિયો", "રૂપિયા", "પૈસા", "ડોલર", "ટકા",
         "દશાંશ", "અને", "થી", "માઈનસ", "પ્લસ", "સવારે", "સાંજે", "વાગ્યે", "વાગીને", "મિનિટ",
         _w("જાન્યુઆરી ફેબ્રુઆરી માર્ચ એપ્રિલ મે જૂન જુલાઈ ઓગસ્ટ સપ્ટેમ્બર ઓક્ટોબર નવેમ્બર ડિસેમ્બર"),
         _w("શૂન્ય એક બે ત્રણ ચાર પાંચ છ સાત આઠ નવ"), {"ડૉ.": "ડૉક્ટર", "ડો.": "ડોક્ટર", "રૂ.": "રૂપિયા"}),
    Lang("bn", "Bengali", "বাংলা", "Beng", "কোটি", "লাখ", "হাজার", "টাকা", "টাকা", "পয়সা", "ডলার", "শতাংশ",
         "দশমিক", "এবং", "থেকে", "মাইনাস", "প্লাস", "সকাল", "সন্ধ্যা", "টা", "টা", "মিনিট",
         _w("জানুয়ারি ফেব্রুয়ারি মার্চ এপ্রিল মে জুন জুলাই আগস্ট সেপ্টেম্বর অক্টোবর নভেম্বর ডিসেম্বর"),
         _w("শূন্য এক দুই তিন চার পাঁচ ছয় সাত আট নয়"), {"ডাঃ": "ডাক্তার", "ডা.": "ডাক্তার", "ড.": "ডক্টর"}),
    Lang("ta", "Tamil", "தமிழ்", "Taml", "கோடி", "லட்சம்", "ஆயிரம்", "ரூபாய்", "ரூபாய்", "பைசா", "டாலர்", "சதவீதம்",
         "புள்ளி", "மற்றும்", "முதல்", "மைனஸ்", "பிளஸ்", "காலை", "மாலை", "மணி", "மணி", "நிமிடம்",
         _w("ஜனவரி பிப்ரவரி மார்ச் ஏப்ரல் மே ஜூன் ஜூலை ஆகஸ்ட் செப்டம்பர் அக்டோபர் நவம்பர் டிசம்பர்"),
         _w("பூஜ்ஜியம் ஒன்று இரண்டு மூன்று நான்கு ஐந்து ஆறு ஏழு எட்டு ஒன்பது"), {"டாக்.": "டாக்டர்", "ரூ.": "ரூபாய்"}),
    Lang("te", "Telugu", "తెలుగు", "Telu", "కోట్ల", "లక్షల", "వేల", "రూపాయి", "రూపాయలు", "పైసలు", "డాలర్లు", "శాతం",
         "పాయింట్", "మరియు", "నుండి", "మైనస్", "ప్లస్", "ఉదయం", "సాయంత్రం", "గంటలకు", "గంటల", "నిమిషాలకు",
         _w("జనవరి ఫిబ్రవరి మార్చి ఏప్రిల్ మే జూన్ జూలై ఆగస్టు సెప్టెంబర్ అక్టోబర్ నవంబర్ డిసెంబర్"),
         _w("సున్నా ఒకటి రెండు మూడు నాలుగు ఐదు ఆరు ఏడు ఎనిమిది తొమ్మిది"), {"డా.": "డాక్టర్", "రూ.": "రూపాయలు"}),
    Lang("kn", "Kannada", "ಕನ್ನಡ", "Knda", "ಕೋಟಿ", "ಲಕ್ಷ", "ಸಾವಿರ", "ರೂಪಾಯಿ", "ರೂಪಾಯಿ", "ಪೈಸೆ", "ಡಾಲರ್", "ಶೇಕಡಾ",
         "ಪಾಯಿಂಟ್", "ಮತ್ತು", "ರಿಂದ", "ಮೈನಸ್", "ಪ್ಲಸ್", "ಬೆಳಿಗ್ಗೆ", "ಸಂಜೆ", "ಗಂಟೆಗೆ", "ಗಂಟೆ", "ನಿಮಿಷ",
         _w("ಜನವರಿ ಫೆಬ್ರವರಿ ಮಾರ್ಚ್ ಏಪ್ರಿಲ್ ಮೇ ಜೂನ್ ಜುಲೈ ಆಗಸ್ಟ್ ಸೆಪ್ಟೆಂಬರ್ ಅಕ್ಟೋಬರ್ ನವೆಂಬರ್ ಡಿಸೆಂಬರ್"),
         _w("ಸೊನ್ನೆ ಒಂದು ಎರಡು ಮೂರು ನಾಲ್ಕು ಐದು ಆರು ಏಳು ಎಂಟು ಒಂಬತ್ತು"), {"ಡಾ.": "ಡಾಕ್ಟರ್", "ರೂ.": "ರೂಪಾಯಿ"}),
    Lang("ml", "Malayalam", "മലയാളം", "Mlym", "കോടി", "ലക്ഷം", "ആയിരം", "രൂപ", "രൂപ", "പൈസ", "ഡോളർ", "ശതമാനം",
         "പോയിന്റ്", "കൂടാതെ", "മുതൽ", "മൈനസ്", "പ്ലസ്", "രാവിലെ", "വൈകുന്നേരം", "മണിക്ക്", "മണി", "മിനിറ്റ്",
         _w("ജനുവരി ഫെബ്രുവരി മാർച്ച് ഏപ്രിൽ മേയ് ജൂൺ ജൂലൈ ഓഗസ്റ്റ് സെപ്റ്റംബർ ഒക്ടോബർ നവംബർ ഡിസംബർ"),
         _w("പൂജ്യം ഒന്ന് രണ്ട് മൂന്ന് നാല് അഞ്ച് ആറ് ഏഴ് എട്ട് ഒമ്പത്"), {"ഡോ.": "ഡോക്ടർ", "രൂ.": "രൂപ"}),
]}

# "one" before crore/lakh/thousand, and the forms those words take when more of the number follows
ONE = {"ta": "ஒரு", "te": "ఒక", "kn": "ಒಂದು", "ml": "ഒരു", "mr": "एक", "gu": "એક", "bn": "এক", "hi": "एक"}
JOINED = {"ta": {"லட்சம்": "லட்சத்து", "ஆயிரம்": "ஆயிரத்து"}, "ml": {"ലക്ഷം": "ലക്ഷത്തി", "ആയിരം": "ആയിരത്തി"},
          "kn": {"ಲಕ್ಷ": "ಲಕ್ಷದ", "ಸಾವಿರ": "ಸಾವಿರದ"}}
SINGLE = {"te": {"కోట్ల": "ఒక కోటి", "లక్షల": "ఒక లక్ష", "వేల": "వెయ్యి"}, "ta": {"ஆயிரம்": "ஆயிரம்"}, "ml": {"ആയിരം": "ആയിരം"}}

# Unicode block start of each script; ISCII-style layout makes these blocks parallel.
SCRIPT_BASE = {"Deva": 0x0900, "Beng": 0x0980, "Gujr": 0x0A80, "Taml": 0x0B80, "Telu": 0x0C00, "Knda": 0x0C80,
               "Mlym": 0x0D00}
SCRIPT_LANG = {"Deva": "hi", "Beng": "bn", "Gujr": "gu", "Taml": "ta", "Telu": "te", "Knda": "kn", "Mlym": "ml"}

# English words common in Indian speech, as Hindi newspapers write them. Others go through IPA.
ENGLISH = dict(p.split("=") for p in """
account=अकाउंट address=एड्रेस agent=एजेंट ai=एआई amount=अमाउंट app=ऐप application=एप्लिकेशन appointment=अपॉइंटमेंट
available=अवेलेबल balance=बैलेंस bank=बैंक bill=बिल book=बुक booking=बुकिंग budget=बजट bus=बस business=बिज़नेस
call=कॉल cancel=कैंसिल car=कार card=कार्ड cash=कैश city=सिटी college=कॉलेज company=कंपनी computer=कंप्यूटर
confirm=कन्फ़र्म contact=कॉन्टैक्ट credit=क्रेडिट customer=कस्टमर date=डेट debit=डेबिट delivery=डिलीवरी demo=डेमो
details=डिटेल्स digital=डिजिटल discount=डिस्काउंट doctor=डॉक्टर document=डॉक्यूमेंट documents=डॉक्यूमेंट्स
download=डाउनलोड email=ईमेल engine=इंजन english=इंग्लिश error=एरर feedback=फ़ीडबैक file=फ़ाइल finance=फ़ाइनेंस
flat=फ़्लैट free=फ़्री good=गुड google=गूगल hello=हैलो help=हेल्प home=होम hospital=हॉस्पिटल hotel=होटल india=इंडिया
insurance=इंश्योरेंस interest=इंटरेस्ट internet=इंटरनेट language=लैंग्वेज link=लिंक loan=लोन location=लोकेशन login=लॉगिन
manager=मैनेजर market=मार्केट meeting=मीटिंग message=मैसेज minute=मिनट mobile=मोबाइल monday=मंडे morning=मॉर्निंग
network=नेटवर्क number=नंबर offer=ऑफ़र office=ऑफ़िस ok=ओके okay=ओके online=ऑनलाइन order=ऑर्डर parking=पार्किंग
password=पासवर्ड payment=पेमेंट phone=फ़ोन please=प्लीज़ plan=प्लान police=पुलिस price=प्राइस problem=प्रॉब्लम
product=प्रोडक्ट project=प्रोजेक्ट property=प्रॉपर्टी rate=रेट refund=रिफ़ंड report=रिपोर्ट sale=सेल school=स्कूल
service=सर्विस site=साइट software=सॉफ़्टवेयर sorry=सॉरी speech=स्पीच staff=स्टाफ़ station=स्टेशन status=स्टेटस
support=सपोर्ट system=सिस्टम team=टीम technology=टेक्नोलॉजी technologies=टेक्नोलॉजीज़ test=टेस्ट text=टेक्स्ट thank=थैंक thanks=थैंक्स ticket=टिकट
time=टाइम today=टुडे train=ट्रेन update=अपडेट video=वीडियो visit=विज़िट voice=वॉइस website=वेबसाइट welcome=वेलकम
whatsapp=व्हाट्सऐप you=यू your=योर the=द and=एंड for=फ़ॉर is=इज़ shribi=श्रीबी bhk=बीएचके dr=डॉक्टर mr=मिस्टर mrs=मिसेज़
kg=किलोग्राम km=किलोमीटर cm=सेंटीमीटर mm=मिलीमीटर gm=ग्राम ml=मिलीलीटर ltr=लीटर hr=घंटे min=मिनट sec=सेकंड
class=क्लास dot=डॉट com=कॉम attherate=ऐट_द_रेट org=ऑर्ग net=नेट due=ड्यू new=न्यू schedule=शेड्यूल tomorrow=टुमॉरो vehicle=व्हीकल
sharma=शर्मा verma=वर्मा kumar=कुमार singh=सिंह gupta=गुप्ता delhi=दिल्ली noida=नोएडा info=इन्फ़ो data=डेटा emi=ईएमआई kyc=केवाईसी otp=ओटीपी
upi=यूपीआई atm=एटीएम sms=एसएमएस gst=जीएसटी pan=पैन aadhaar=आधार aadhar=आधार sim=सिम wifi=वाईफ़ाई
sqft=स्क्वेयर फ़ीट gb=जीबी mb=एमबी pvt=प्राइवेट ltd=लिमिटेड no=नंबर vs=वर्सेस
""".replace("स्क्वेयर फ़ीट", "स्क्वेयर_फ़ीट").split())
ENGLISH = {k: v.replace("_", " ") for k, v in ENGLISH.items()}

# Indian first names, surnames and cities. Read as English they come out wrong (Kuldeep -> कल्डीप).
# Names that are also everyday words (das, gill, ram, milan) are left out.
NAMES = dict(p.split("=") for p in """
asha=आशा arjun=अर्जुन kuldeep=कुलदीप vikram=विक्रम priya=प्रिया neha=नेहा simran=सिमरन beenu=बीनू anita=अनीता sunita=सुनीता
kavita=कविता savita=सविता babita=बबीता geeta=गीता gita=गीता seeta=सीता sita=सीता reena=रीना meena=मीना veena=वीना seema=सीमा
rekha=रेखा usha=उषा lata=लता hema=हेमा jyoti=ज्योति pooja=पूजा puja=पूजा aarti=आरती arti=आरती nisha=निशा ritu=रितु neetu=नीतू
shweta=श्वेता swati=स्वाति sneha=स्नेहा shreya=श्रेया divya=दिव्या kavya=काव्या ananya=अनन्या aishwarya=ऐश्वर्या anjali=अंजलि
deepika=दीपिका radhika=राधिका monika=मोनिका sonia=सोनिया sonika=सोनिका payal=पायल komal=कोमल kajal=काजल muskan=मुस्कान
sapna=सपना suman=सुमन kiran=किरण poonam=पूनम preeti=प्रीति priti=प्रीति priyanka=प्रियंका rashmi=रश्मि sakshi=साक्षी
shalini=शालिनी shilpa=शिल्पा smita=स्मिता sushma=सुषमा tanya=तान्या vandana=वंदना vidya=विद्या lakshmi=लक्ष्मी laxmi=लक्ष्मी
meera=मीरा radha=राधा saroj=सरोज manisha=मनीषा mamta=ममता megha=मेघा garima=गरिमा ishita=इशिता khushboo=ख़ुशबू nidhi=निधि
pallavi=पल्लवी richa=ऋचा ruchi=रुचि sarita=सरिता sangeeta=संगीता shobha=शोभा archana=अर्चना aparna=अपर्णा bhavna=भावना
chitra=चित्रा farah=फ़राह fatima=फ़ातिमा ayesha=आयशा zoya=ज़ोया priyamvada=प्रियंवदा
rohan=रोहन rohit=रोहित rahul=राहुल raj=राज rajesh=राजेश rakesh=राकेश ramesh=रमेश suresh=सुरेश mahesh=महेश mukesh=मुकेश
naresh=नरेश dinesh=दिनेश ganesh=गणेश umesh=उमेश yogesh=योगेश nilesh=नीलेश ritesh=रितेश hitesh=हितेश jitesh=जितेश
lokesh=लोकेश amit=अमित sumit=सुमित ajit=अजीत anil=अनिल sunil=सुनील ajay=अजय vijay=विजय sanjay=संजय vinay=विनय uday=उदय
sandeep=संदीप pradeep=प्रदीप deepak=दीपक jagdeep=जगदीप gurdeep=गुरदीप mandeep=मनदीप hardeep=हरदीप amardeep=अमरदीप
manoj=मनोज pankaj=पंकज neeraj=नीरज dheeraj=धीरज suraj=सूरज manish=मनीष ashish=आशीष satish=सतीश girish=गिरीश harish=हरीश
jagdish=जगदीश nitish=नीतीश ravi=रवि ashok=अशोक alok=आलोक vivek=विवेक abhishek=अभिषेक vishal=विशाल vikas=विकास
prakash=प्रकाश akash=आकाश aakash=आकाश subhash=सुभाष avinash=अविनाश kailash=कैलाश karan=करण arun=अरुण varun=वरुण
tarun=तरुण nitin=नितिन sachin=सचिन vipin=विपिन jatin=जतिन ashwin=अश्विन naveen=नवीन praveen=प्रवीण pravin=प्रवीण
gaurav=गौरव saurabh=सौरभ sourabh=सौरभ sourav=सौरव anand=आनंद arvind=अरविंद govind=गोविंद gopal=गोपाल mohan=मोहन sohan=सोहन
madan=मदन pawan=पवन pavan=पवन aman=अमन ankit=अंकित ankur=अंकुर anuj=अनुज aditya=आदित्य aarav=आरव ayush=आयुष
piyush=पीयूष harsh=हर्ष hemant=हेमंत jitendra=जितेंद्र mahendra=महेंद्र narendra=नरेंद्र rajendra=राजेंद्र
surendra=सुरेंद्र virendra=वीरेंद्र devendra=देवेंद्र dharmendra=धर्मेंद्र krishna=कृष्णा krishnan=कृष्णन kartik=कार्तिक
kunal=कुणाल lalit=ललित mayank=मयंक mohit=मोहित nikhil=निखिल parth=पार्थ pratham=प्रथम pratik=प्रतीक prateek=प्रतीक
rajat=रजत rajeev=राजीव rajiv=राजीव sanjeev=संजीव sanjiv=संजीव ranjit=रंजीत sagar=सागर sahil=साहिल shiv=शिव shivam=शिवम
shubham=शुभम siddharth=सिद्धार्थ sonu=सोनू monu=मोनू tushar=तुषार vinod=विनोद vishnu=विष्णु yash=यश imran=इमरान
salman=सलमान irfan=इरफ़ान arif=आरिफ़ mohammed=मोहम्मद mohammad=मोहम्मद ahmed=अहमद harpreet=हरप्रीत gurpreet=गुरप्रीत
manpreet=मनप्रीत jaspreet=जसप्रीत
agarwal=अग्रवाल aggarwal=अग्रवाल ahuja=आहूजा ansari=अंसारी arora=अरोड़ा banerjee=बनर्जी bansal=बंसल bhatia=भाटिया
bhatt=भट्ट bisht=बिष्ट chatterjee=चटर्जी chaturvedi=चतुर्वेदी chaudhary=चौधरी chaudhari=चौधरी choudhary=चौधरी
chauhan=चौहान chouhan=चौहान chopra=चोपड़ा desai=देसाई deshmukh=देशमुख dhawan=धवन dubey=दुबे dwivedi=द्विवेदी ghosh=घोष
goel=गोयल goyal=गोयल hussain=हुसैन iyer=अय्यर jadhav=जाधव jain=जैन jha=झा joshi=जोशी kapoor=कपूर kapur=कपूर kaur=कौर
khan=ख़ान khanna=खन्ना kohli=कोहली kulkarni=कुलकर्णी malhotra=मल्होत्रा mehta=मेहता menon=मेनन mishra=मिश्रा
mukherjee=मुखर्जी naidu=नायडू nair=नायर negi=नेगी pandey=पांडे parmar=परमार patel=पटेल pathak=पाठक patil=पाटिल
pawar=पवार pillai=पिल्लई qureshi=क़ुरैशी rajput=राजपूत rao=राव rathore=राठौर rawat=रावत reddy=रेड्डी saxena=सक्सेना
sethi=सेठी shah=शाह sheikh=शेख़ shaikh=शेख़ shinde=शिंदे shukla=शुक्ला siddiqui=सिद्दीक़ी sinha=सिन्हा solanki=सोलंकी
srivastava=श्रीवास्तव shrivastava=श्रीवास्तव thakur=ठाकुर tiwari=तिवारी tripathi=त्रिपाठी trivedi=त्रिवेदी tyagi=त्यागी
varma=वर्मा vyas=व्यास yadav=यादव
agra=आगरा ahmedabad=अहमदाबाद amritsar=अमृतसर bengaluru=बेंगलुरु bangalore=बैंगलोर bhopal=भोपाल chandigarh=चंडीगढ़
chennai=चेन्नई dehradun=देहरादून faridabad=फ़रीदाबाद ghaziabad=ग़ाज़ियाबाद goa=गोवा gurgaon=गुड़गाँव gurugram=गुरुग्राम
hyderabad=हैदराबाद indore=इंदौर jaipur=जयपुर jodhpur=जोधपुर kanpur=कानपुर kolkata=कोलकाता lucknow=लखनऊ ludhiana=लुधियाना
mathura=मथुरा meerut=मेरठ nagpur=नागपुर nashik=नासिक patna=पटना pune=पुणे ranchi=राँची surat=सूरत thane=ठाणे
udaipur=उदयपुर varanasi=वाराणसी
""".split())
ENGLISH.update(NAMES)

# Hindi typed in Roman letters. Words that are also common English words (to, is, the, me, us) are decided by context.
ROMAN_HINDI = dict(p.split("=") for p in """
aap=आप aapka=आपका aapki=आपकी aapke=आपके aapko=आपको aapne=आपने aapse=आपसे main=मैं mein=में mai=मैं mujhe=मुझे mera=मेरा
meri=मेरी mere=मेरे hum=हम hume=हमें humein=हमें hamara=हमारा hamari=हमारी hamare=हमारे humara=हमारा humari=हमारी
humare=हमारे tum=तुम tumhara=तुम्हारा tumhari=तुम्हारी tu=तू woh=वह wo=वो vo=वो yeh=यह ye=ये hai=है hain=हैं hoon=हूँ hun=हूँ
hu=हूँ ho=हो tha=था thi=थी the_=थे hoga=होगा hogi=होगी honge=होंगे hona=होना hota=होता hoti=होती hote=होते hua=हुआ hui=हुई hue=हुए
kya=क्या kyun=क्यों kyon=क्यों kyu=क्यों kaise=कैसे kaisa=कैसा kaisi=कैसी kab=कब kahan=कहाँ kaha=कहाँ kaun=कौन kitna=कितना
kitni=कितनी kitne=कितने kuch=कुछ koi=कोई ka=का ki=की ke=के ko=को se=से par=पर pe=पे tak=तक aur=और ya=या lekin=लेकिन
magar=मगर agar=अगर toh=तो bhi=भी hi_=ही nahi=नहीं nahin=नहीं nhi=नहीं na=ना mat=मत haan=हाँ han=हाँ ji=जी jee=जी
namaste=नमस्ते namaskar=नमस्कार dhanyavaad=धन्यवाद dhanyavad=धन्यवाद shukriya=शुक्रिया kripya=कृपया theek=ठीक thik=ठीक
accha=अच्छा acha=अच्छा achha=अच्छा achhi=अच्छी acchi=अच्छी acche=अच्छे bahut=बहुत bohot=बहुत bahot=बहुत thoda=थोड़ा thodi=थोड़ी
sab=सब sabhi=सभी abhi=अभी aaj=आज kal=कल parso=परसों subah=सुबह shaam=शाम raat=रात din=दिन samay=समय baje=बजे ghar=घर
kaam=काम baat=बात naam=नाम paisa=पैसा paise=पैसे rupaye=रुपये rupay=रुपये rupees=रुपये log=लोग dost=दोस्त bhai=भाई behen=बहन
kar=कर karo=करो kare=करे karein=करें karen=करें karna=करना karne=करने karni=करनी karta=करता karti=करती karte=करते kiya=किया
kijiye=कीजिए kariye=करिए raha=रहा rahi=रही rahe=रहे gaya=गया gayi=गई gaye=गए jana=जाना jaana=जाना jao=जाओ aao=आओ aana=आना
aaiye=आइए aayega=आएगा jayega=जाएगा karunga=करूँगा karungi=करूँगी karenge=करेंगे chahiye=चाहिए chahte=चाहते chahta=चाहता
chahti=चाहती sakta=सकता sakti=सकती sakte=सकते bol=बोल bolo=बोलो boliye=बोलिए bataiye=बताइए batao=बताओ bata=बता batana=बताना
suno=सुनो suniye=सुनिए dekho=देखो dekhiye=देखिए de=दे do_=दो dijiye=दीजिए diya=दिया le=ले lena=लेना lijiye=लीजिए liya=लिया
liye=लिए wala=वाला wali=वाली wale=वाले saath=साथ baad=बाद pehle=पहले phir=फिर fir=फिर yahan=यहाँ yaha=यहाँ wahan=वहाँ
waha=वहाँ bharat=भारत hindi=हिन्दी dilli=दिल्ली mumbai=मुंबई sahab=साहब sir_=सर madam=मैडम zaroor=ज़रूर jaldi=जल्दी
iska=इसका iski=इसकी iske=इसके uska=उसका uski=उसकी uske=उसके apna=अपना apni=अपनी apne=अपने ek=एक teen=तीन chaar=चार paanch=पाँच
madad=मदद khabar=ख़बर safar=सफ़र sawaal=सवाल sawal=सवाल jawab=जवाब jawaab=जवाब samajh=समझ samajhna=समझना pata=पता galat=ग़लत sahi=सही
paas=पास door=दूर andar=अंदर bahar=बाहर upar=ऊपर neeche=नीचे aage=आगे peeche=पीछे kaafi=काफ़ी kafi=काफ़ी bilkul=बिल्कुल shayad=शायद
hamesha=हमेशा kabhi=कभी jab=जब tab=तब jaise=जैसे waise=वैसे isliye=इसलिए kyunki=क्योंकि kyonki=क्योंकि matlab=मतलब pyar=प्यार
khush=ख़ुश khushi=ख़ुशी dhyan=ध्यान zindagi=ज़िंदगी duniya=दुनिया desh=देश log=लोग bache=बच्चे bacche=बच्चे maa=माँ pita=पिता
kharid=ख़रीद bech=बेच mil=मिल milega=मिलेगा milenge=मिलेंगे mila=मिला mile=मिले bhej=भेज bheja=भेजा rakh=रख chal=चल chalo=चलो
aapne=आपने unka=उनका unki=उनकी unke=उनके unko=उनको inka=इनका isko=इसको usko=उसको kisi=किसी kis=किस jo=जो sirf=सिर्फ़ bas=बस
raha=रहा jankari=जानकारी jaankari=जानकारी swagat=स्वागत intezar=इंतज़ार intezaar=इंतज़ार pareshani=परेशानी dikkat=दिक्कत
swagat=स्वागत rasta=रास्ता dhanyawad=धन्यवाद dhanyawaad=धन्यवाद padhai=पढ़ाई bada=बड़ा badi=बड़ी bade=बड़े padhna=पढ़ना ladka=लड़का ladki=लड़की
""".split())
ROMAN_HINDI = {k.rstrip("_"): v for k, v in ROMAN_HINDI.items()}
AMBIGUOUS_ROMAN = {"the", "do", "hi", "sir", "main", "par", "log", "hue", "de", "hum", "mat", "tak", "din", "bata", "kar", "door", "mile", "mil", "bas", "jab", "tab", "pita", "chal", "bache", "kis", "sahi"}
