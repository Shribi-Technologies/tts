"""Indian names: people and cities, with their Hindi spelling, and rules for names that are not listed.

Read as English they come out wrong (Kunal -> कनैल). To fix a name, add it to NAMES as roman=हिन्दी.
"""
from __future__ import annotations

import re

NAMES = dict(p.split("=") for p in """
aadarsh=आदर्श aadesh=आदेश aadhya=आध्या aaditya=आदित्य aakash=आकाश aarav=आरव aarohi=आरोही aarti=आरती aasha=आशा aashish=आशीष
abdul=अब्दुल abhay=अभय abhijeet=अभिजीत abhijit=अभिजीत abhilash=अभिलाष abhinav=अभिनव abhishek=अभिषेक acharya=आचार्य
adani=अदानी adarsh=आदर्श adil=आदिल aditya=आदित्य advait=अद्वैत advani=आडवाणी afzal=अफ़ज़ल agarwal=अग्रवाल aggarwal=अग्रवाल
agra=आगरा ahmed=अहमद ahmedabad=अहमदाबाद ahuja=आहूजा aisha=आयशा aishwarya=ऐश्वर्या ajay=अजय ajeet=अजीत ajit=अजीत ajmer=अजमेर
akanksha=आकांक्षा akash=आकाश akhil=अखिल akhilesh=अखिलेश akram=अकरम akshara=अक्षरा akshat=अक्षत akshay=अक्षय aligarh=अलीगढ़
alka=अलका allahabad=इलाहाबाद alok=आलोक altaf=अल्ताफ़ aman=अमन amar=अमर amardeep=अमरदीप ambala=अंबाला ambani=अंबानी
ambedkar=अंबेडकर ambika=अंबिका amisha=अमीषा amit=अमित amitabh=अमिताभ amol=अमोल amrit=अमृत amrita=अमृता amritsar=अमृतसर
amruta=अमृता anamika=अनामिका anand=आनंद anant=अनंत ananya=अनन्या anas=अनस andheri=अंधेरी angad=अंगद aniket=अनिकेत anil=अनिल
anirudh=अनिरुद्ध anish=अनीश anisha=अनीशा anita=अनीता anjali=अंजलि anjana=अंजना anju=अंजू anjum=अंजुम ankit=अंकित ankur=अंकुर
annapurna=अन्नपूर्णा anoop=अनूप ansari=अंसारी anshika=अंशिका anshu=अंशु anshul=अंशुल anuj=अनुज anup=अनूप anupam=अनुपम
anupama=अनुपमा anuradha=अनुराधा anurag=अनुराग anusha=अनुषा anushka=अनुष्का aparna=अपर्णा apoorva=अपूर्वा apte=आप्टे
apurva=अपूर्वा archana=अर्चना archit=अर्चित arif=आरिफ़ arjun=अर्जुन arnav=अर्णव arora=अरोड़ा arpit=अर्पित arpita=अर्पिता
arti=आरती arun=अरुण aruna=अरुणा arvi=आरवी arvind=अरविंद asha=आशा ashish=आशीष ashok=अशोक ashwin=अश्विन asif=आसिफ़ aslam=असलम
asmita=अस्मिता asthana=अस्थाना atul=अतुल aurangabad=औरंगाबाद avani=अवनि avinash=अविनाश avni=अवनि awasthi=अवस्थी ayesha=आयशा
ayodhya=अयोध्या ayush=आयुष azhar=अज़हर babita=बबीता bagga=बग्गा bajaj=बजाज bajpai=बाजपेयी bakshi=बख्शी balaji=बालाजी
balram=बलराम bandra=बांद्रा banerjee=बनर्जी bangalore=बैंगलोर bansal=बंसल bareilly=बरेली barkha=बरखा barua=बरुआ basu=बसु
batra=बत्रा bedi=बेदी beenu=बीनू bengal=बंगाल bengaluru=बेंगलुरु bhalla=भल्ला bhandari=भंडारी bhanu=भानु bharadwaj=भारद्वाज
bharati=भारती bhardwaj=भारद्वाज bharti=भारती bhasin=भसीन bhaskar=भास्कर bhatia=भाटिया bhatt=भट्ट bhattacharya=भट्टाचार्य
bhavesh=भावेश bhavna=भावना bhavya=भव्या bhawna=भावना bhilai=भिलाई bhim=भीम bhopal=भोपाल bhosale=भोसले bhosle=भोसले
bhubaneswar=भुवनेश्वर bhumi=भूमि bhumika=भूमिका bhupesh=भूपेश bhushan=भूषण bhuvan=भुवन bihar=बिहार bikaner=बीकानेर
bilal=बिलाल bindu=बिंदु birbal=बीरबल birla=बिड़ला bisht=बिष्ट biswas=बिस्वास bora=बोरा borivali=बोरीवली brijesh=बृजेश
bulandshahr=बुलंदशहर chaitanya=चैतन्य chakraborty=चक्रवर्ती chakravarti=चक्रवर्ती chanchal=चंचल chandan=चंदन
chandigarh=चंडीगढ़ chandni=चाँदनी chandra=चंद्र chandrakant=चंद्रकांत charan=चरण charu=चारु chatterjee=चटर्जी
chaturvedi=चतुर्वेदी chaudhari=चौधरी chaudhary=चौधरी chauhan=चौहान chawla=चावला chennai=चेन्नई chetan=चेतन chetna=चेतना
chhabra=छाबड़ा chhavi=छवि chhaya=छाया chirag=चिराग chitra=चित्रा chopra=चोपड़ा choudhary=चौधरी chouhan=चौहान
coimbatore=कोयंबटूर cuttack=कटक dadar=दादर dahiya=दहिया daksh=दक्ष dalal=दलाल daljeet=दलजीत dalmia=डालमिया damini=दामिनी
dange=डांगे darshan=दर्शन darshana=दर्शना dayanand=दयानंद debashish=देबाशीष deeksha=दीक्षा deepa=दीपा deepak=दीपक
deepali=दीपाली deepanshu=दीपांशु deepika=दीपिका deepti=दीप्ति dehradun=देहरादून desai=देसाई deshmukh=देशमुख
deshpande=देशपांडे dev=देव devansh=देवांश devendra=देवेंद्र devika=देविका devyani=देवयानी dhanraj=धनराज dhanush=धनुष
dharam=धरम dharma=धर्म dharmendra=धर्मेंद्र dhawan=धवन dheeraj=धीरज dhillon=ढिल्लों dhruv=ध्रुव dhruva=ध्रुव
digvijay=दिग्विजय diksha=दीक्षा dikshit=दीक्षित dileep=दिलीप dilip=दिलीप dilshad=दिलशाद dinesh=दिनेश dipti=दीप्ति disha=दिशा
divya=दिव्या dixit=दीक्षित diya=दीया dogra=डोगरा dubey=दुबे durga=दुर्गा durgesh=दुर्गेश dutt=दत्त dutta=दत्ता dwarka=द्वारका
dwivedi=द्विवेदी ekta=एकता esha=ईशा eshwar=ईश्वर faisal=फ़ैसल faizan=फ़ैज़ान farah=फ़राह farhan=फ़रहान farida=फ़रीदा
faridabad=फ़रीदाबाद fatima=फ़ातिमा feroz=फ़िरोज़ firoz=फ़िरोज़ gagan=गगन gaikwad=गायकवाड़ gajanan=गजानन gajendra=गजेंद्र
gandhi=गाँधी gandhinagar=गांधीनगर ganesh=गणेश garg=गर्ग garima=गरिमा gaurav=गौरव gauri=गौरी gautam=गौतम gautami=गौतमी
gayatri=गायत्री geeta=गीता geetanjali=गीतांजलि ghanshyam=घनश्याम ghaziabad=ग़ाज़ियाबाद ghosh=घोष giriraj=गिरिराज girish=गिरीश
gita=गीता goa=गोवा goel=गोयल gokhale=गोखले gopal=गोपाल gorakhpur=गोरखपुर goregaon=गोरेगाँव govind=गोविंद gowda=गौड़ा
goyal=गोयल grover=ग्रोवर gujarat=गुजरात gulati=गुलाटी gulshan=गुलशन gulzar=गुलज़ार gunjan=गुंजन guntur=गुंटूर gurdeep=गुरदीप
gurgaon=गुड़गाँव gurmeet=गुरमीत gurpreet=गुरप्रीत guru=गुरु gurugram=गुरुग्राम guwahati=गुवाहाटी gwalior=ग्वालियर hamid=हामिद
handa=हांडा hansraj=हंसराज hanuman=हनुमान hapur=हापुड़ hardeep=हरदीप hari=हरि haridas=हरिदास haridwar=हरिद्वार
harinder=हरिंदर harish=हरीश harpreet=हरप्रीत harsh=हर्ष harshad=हर्षद harshal=हर्षल harshit=हर्षित harshita=हर्षिता
haryana=हरियाणा hasan=हसन heena=हीना hegde=हेगड़े hema=हेमा hemant=हेमंत hemlata=हेमलता hetal=हेतल himachal=हिमाचल
himani=हिमानी himanshu=हिमांशु hina=हीना hisar=हिसार hitesh=हितेश hooda=हुड्डा hrithik=ऋतिक hritik=ऋतिक hussain=हुसैन
hyderabad=हैदराबाद ibrahim=इब्राहिम imran=इमरान inamdar=इनामदार indira=इंदिरा indore=इंदौर indrani=इंद्राणी indu=इंदु
iqbal=इक़बाल irfan=इरफ़ान irshad=इरशाद isha=ईशा ishaan=ईशान ishan=ईशान ishita=इशिता ishwar=ईश्वर iyer=अय्यर jabalpur=जबलपुर
jadhav=जाधव jagan=जगन jagannath=जगन्नाथ jagat=जगत jagdeep=जगदीप jagdish=जगदीश jagriti=जागृति jai=जय jaideep=जयदीप jain=जैन
jaipur=जयपुर jaisalmer=जैसलमेर jaiswal=जायसवाल jalandhar=जालंधर jammu=जम्मू jamnagar=जामनगर jamshedpur=जमशेदपुर jaspal=जसपाल
jaspreet=जसप्रीत jaswant=जसवंत jatin=जतिन javed=जावेद jay=जय jaya=जया jayant=जयंत jayanti=जयंती jayesh=जयेश
jeetendra=जितेंद्र jeevan=जीवन jha=झा jhansi=झाँसी jigar=जिगर jignesh=जिग्नेश jindal=जिंदल jitendra=जितेंद्र jitesh=जितेश
jodhpur=जोधपुर joshi=जोशी jugal=जुगल juhi=जूही junaid=जुनैद juneja=जुनेजा jyoti=ज्योति kabir=कबीर kadam=कदम kailas=कैलास
kailash=कैलाश kajal=काजल kakkar=कक्कड़ kalpana=कल्पना kalpesh=कल्पेश kalyan=कल्याण kalyani=कल्याणी kamal=कमल kamala=कमला
kamat=कामत kamble=कांबले kamini=कामिनी kamla=कमला kamlesh=कमलेश kamran=कामरान kanchan=कंचन kanhaiya=कन्हैया kanika=कनिका
kanpur=कानपुर kanta=कांता kapadia=कपाड़िया kapil=कपिल kapoor=कपूर kapur=कपूर karan=करण karim=करीम karishma=करिश्मा
karnal=करनाल karnataka=कर्नाटक karthik=कार्तिक kartik=कार्तिक kartikeya=कार्तिकेय karuna=करुणा kashish=कशिश kashmir=कश्मीर
kashyap=कश्यप kaur=कौर kaushal=कौशल kaushik=कौशिक kaveri=कावेरी kavita=कविता kavya=काव्या kedar=केदार kerala=केरल keshav=केशव
ketan=केतन khalid=ख़ालिद khan=ख़ान khandelwal=खंडेलवाल khanna=खन्ना khatri=खत्री khurana=खुराना khushboo=ख़ुशबू khyati=ख्याति
kiran=किरण kirti=कीर्ति kishan=किशन kishor=किशोर kishore=किशोर kochi=कोच्चि kohli=कोहली kolkata=कोलकाता komal=कोमल kota=कोटा
koyal=कोयल kripa=कृपा krish=कृष krishan=कृष्ण krishna=कृष्णा krishnakant=कृष्णकांत krishnan=कृष्णन kriti=कृति kritika=कृतिका
kshitij=क्षितिज kuldeep=कुलदीप kulkarni=कुलकर्णी kulshreshtha=कुलश्रेष्ठ kumari=कुमारी kumud=कुमुद kunal=कुणाल kundan=कुंदन
kunti=कुंती kush=कुश kushal=कुशल kusum=कुसुम lakhan=लखन lakshay=लक्ष्य lakshman=लक्ष्मण lakshmi=लक्ष्मी lakshya=लक्ष्य
lalit=ललित lalita=ललिता lalwani=लालवानी lata=लता lavanya=लावण्या laxman=लक्ष्मण laxmi=लक्ष्मी leela=लीला leena=लीना lila=लीला
lohia=लोहिया lokendra=लोकेंद्र lokesh=लोकेश lucknow=लखनऊ ludhiana=लुधियाना luthra=लूथरा madan=मदन madhav=माधव madhavi=माधवी
madhu=मधु madhukar=मधुकर madhur=मधुर madhuri=माधुरी madhusudan=मधुसूदन mahadev=महादेव mahajan=महाजन maharashtra=महाराष्ट्र
mahaveer=महावीर mahavir=महावीर mahendra=महेंद्र mahesh=महेश maheshwari=माहेश्वरी mahima=महिमा mahipal=महिपाल
malhotra=मल्होत्रा malik=मलिक malini=मालिनी mallick=मलिक mamta=ममता manas=मानस manasi=मानसी mandal=मंडल mandar=मंदार
mandeep=मनदीप manesar=मानेसर mangal=मंगल mangaluru=मंगलुरु mangesh=मंगेश manik=माणिक manish=मनीष manisha=मनीषा manju=मंजू
manjula=मंजुला manjusha=मंजूषा manmohan=मनमोहन manohar=मनोहर manoj=मनोज manoranjan=मनोरंजन manpreet=मनप्रीत mansi=मानसी
mansoor=मंसूर maruti=मारुति mathur=माथुर mathura=मथुरा maurya=मौर्य maya=माया mayank=मयंक meena=मीना meera=मीरा meerut=मेरठ
megha=मेघा mehta=मेहता mehul=मेहुल menon=मेनन milind=मिलिंद mishra=मिश्रा misra=मिश्रा mitali=मिताली mithun=मिथुन
mittal=मित्तल modi=मोदी mohammad=मोहम्मद mohammed=मोहम्मद mohan=मोहन mohapatra=महापात्र mohit=मोहित monika=मोनिका monu=मोनू
moradabad=मुरादाबाद mridul=मृदुल mrinal=मृणाल mrunal=मृणाल mubarak=मुबारक mukesh=मुकेश mukherjee=मुखर्जी mukul=मुकुल
munjal=मुंजाल murali=मुरली murari=मुरारी murthy=मूर्ति murty=मूर्ति muskan=मुस्कान mustafa=मुस्तफ़ा mysore=मैसूर
mysuru=मैसूरु nagesh=नागेश nagpal=नागपाल nagpur=नागपुर naidu=नायडू naina=नैना nainital=नैनीताल nair=नायर nakul=नकुल naman=नमन
namita=नमिता namrata=नम्रता nanda=नंदा nandan=नंदन nandini=नंदिनी nandita=नंदिता nandkishor=नंदकिशोर narang=नारंग
narayan=नारायण narayanan=नारायणन narendra=नरेंद्र naresh=नरेश nargis=नरगिस narinder=नरिंदर narottam=नरोत्तम naseem=नसीम
nashik=नासिक naveen=नवीन navi=नवी navjot=नवजोत navya=नव्या nawaz=नवाज़ nayan=नयन nayana=नयना neel=नील neelam=नीलम
neelesh=नीलेश neelima=नीलिमा neena=नीना neeraj=नीरज neeta=नीता neetu=नीतू negi=नेगी neha=नेहा nehru=नेहरू nidhi=निधि
nigam=निगम nihal=निहाल niharika=निहारिका nikhil=निखिल nikita=निकिता nilam=नीलम nilesh=नीलेश nimisha=निमिषा niraj=नीरज
niranjan=निरंजन nirav=नीरव nirmal=निर्मल nirmala=निर्मला nirupama=निरुपमा nisha=निशा nishant=निशांत nishtha=निष्ठा nishu=निशु
nita=नीता nitesh=नीतेश nitin=नितिन nitish=नीतीश nitya=नित्या nivedita=निवेदिता nupur=नूपुर nusrat=नुसरत oberoi=ओबेरॉय
odisha=ओडिशा ojha=ओझा om=ओम omkar=ओमकार omprakash=ओमप्रकाश onkar=ओंकार oswal=ओसवाल padhi=पाढ़ी padma=पद्मा palak=पलक
palash=पलाश pallavi=पल्लवी panaji=पणजी panda=पांडा pandey=पांडे pandit=पंडित pandurang=पांडुरंग pandya=पंड्या panipat=पानीपत
pankaj=पंकज pankhuri=पंखुड़ी panvel=पनवेल parag=पराग paras=पारस parashar=पाराशर parekh=पारेख paresh=परेश pari=परी
parikh=पारिख parmar=परमार parminder=परमिंदर parth=पार्थ parul=पारुल parvati=पार्वती parveen=परवीन parvez=परवेज़ patel=पटेल
pathak=पाठक pathan=पठान patiala=पटियाला patil=पाटिल patna=पटना pavan=पवन pawan=पवन pawar=पवार payal=पायल pendse=पेंडसे
phadke=फड़के phool=फूल pillai=पिल्लई piyush=पीयूष pooja=पूजा poonam=पूनम poornima=पूर्णिमा poorva=पूर्वा powai=पवई
prabha=प्रभा prabhakar=प्रभाकर prabhat=प्रभात prabhu=प्रभु prachi=प्राची pradeep=प्रदीप pradesh=प्रदेश pradhan=प्रधान
pradnya=प्रज्ञा pragati=प्रगति pragya=प्रज्ञा prajakta=प्राजक्ता prajapati=प्रजापति prakash=प्रकाश prakriti=प्रकृति
pramila=प्रमिला pramod=प्रमोद pranali=प्रणाली pranav=प्रणव pranay=प्रणय pranjal=प्रांजल prasad=प्रसाद prasanna=प्रसन्न
prashant=प्रशांत pratap=प्रताप prateek=प्रतीक pratham=प्रथम pratibha=प्रतिभा pratik=प्रतीक pratiksha=प्रतीक्षा
pratima=प्रतिमा praveen=प्रवीण pravesh=प्रवेश pravin=प्रवीण prayagraj=प्रयागराज preetam=प्रीतम preeti=प्रीति prem=प्रेम
premchand=प्रेमचंद prerana=प्रेरणा prerna=प्रेरणा pritam=प्रीतम pritesh=प्रीतेश prithvi=पृथ्वी priti=प्रीति priya=प्रिया
priyamvada=प्रियंवदा priyanka=प्रियंका priyansh=प्रियांश priyanshu=प्रियांशु priyesh=प्रियेश puja=पूजा pulkit=पुलकित
pune=पुणे puneet=पुनीत punit=पुनीत punjab=पंजाब puri=पुरी purnima=पूर्णिमा purohit=पुरोहित purushottam=पुरुषोत्तम
pushkar=पुष्कर pushpa=पुष्पा pushpendra=पुष्पेंद्र qureshi=क़ुरैशी radha=राधा radhika=राधिका raghav=राघव raghu=रघु
raghunath=रघुनाथ raghuveer=रघुवीर rahim=रहीम rahul=राहुल raina=रैना raipur=रायपुर raj=राज rajan=राजन rajani=रजनी
rajaram=राजाराम rajasthan=राजस्थान rajat=रजत rajeev=राजीव rajendra=राजेंद्र rajesh=राजेश rajiv=राजीव rajkot=राजकोट
rajkumar=राजकुमार rajni=रजनी rajnish=रजनीश rajput=राजपूत rajshree=राजश्री raju=राजू rakesh=राकेश rakhi=राखी ramakant=रमाकांत
ramakrishna=रामकृष्ण raman=रमन rambabu=रामबाबू ramchandra=रामचंद्र ramesh=रमेश ramu=रामू rana=राणा ranbir=रणबीर ranchi=राँची
randhir=रणधीर rani=रानी ranjit=रंजीत ranveer=रणवीर rao=राव rashi=राशि rashid=राशिद rashida=राशिदा rashmi=रश्मि rasik=रसिक
rastogi=रस्तोगी ratan=रतन rathod=राठौड़ rathore=राठौर rati=रति raunak=रौनक raveena=रवीना ravi=रवि ravinder=रविंदर
ravindra=रवींद्र rawat=रावत reddy=रेड्डी reema=रीमा reena=रीना rekha=रेखा renu=रेणु renuka=रेणुका reshma=रेशमा reva=रेवा
revathi=रेवती revati=रेवती richa=ऋचा riddhi=रिद्धि rishabh=ऋषभ rishi=ऋषि rishikesh=ऋषिकेश ritesh=रितेश ritika=रितिका
ritu=रितु ritvik=ऋत्विक riya=रिया rizwan=रिज़वान rohan=रोहन rohilla=रोहिल्ला rohini=रोहिणी rohit=रोहित rohtash=रोहताश
roopa=रूपा roorkee=रुड़की roshan=रोशन roshni=रोशनी rubina=रुबीना ruchi=रुचि rudra=रुद्र rukmini=रुक्मिणी rupa=रूपा
rupali=रूपाली rupesh=रूपेश rustam=रुस्तम saanvi=सान्वी sachdeva=सचदेवा sachin=सचिन sachit=सचित sadhana=साधना sadhna=साधना
sagar=सागर saharanpur=सहारनपुर sahgal=सहगल sahiba=साहिबा sahil=साहिल sahoo=साहू sahu=साहू saif=सैफ़ saini=सैनी sakina=सकीना
sakshi=साक्षी salman=सलमान salunkhe=सालुंखे samant=सामंत samar=समर sameer=समीर samiksha=समीक्षा samir=समीर samriddhi=समृद्धि
sana=सना sandeep=संदीप sandhu=संधू sandhya=संध्या sangeeta=संगीता sangram=संग्राम sania=सानिया sanika=सानिका sanjana=संजना
sanjay=संजय sanjeev=संजीव sanjiv=संजीव sankalp=संकल्प sanket=संकेत santosh=संतोष sanvi=सान्वी sapna=सपना saraswati=सरस्वती
sarika=सारिका sarita=सरिता sarkar=सरकार saroj=सरोज sarthak=सार्थक sarvesh=सर्वेश satendra=सतेंद्र satish=सतीश satya=सत्या
satyam=सत्यम satyanarayan=सत्यनारायण satyendra=सत्येंद्र saurabh=सौरभ savita=सविता savitri=सावित्री sawant=सावंत
saxena=सक्सेना seema=सीमा seemant=सीमंत seeta=सीता sehgal=सहगल sekhon=सेखों sengupta=सेनगुप्ता seth=सेठ sethi=सेठी
shabana=शबाना shabnam=शबनम shah=शाह shaikh=शेख़ shaila=शैला shailendra=शैलेंद्र shailesh=शैलेश shakti=शक्ति
shakuntala=शकुंतला shalini=शालिनी shalu=शालू shambhu=शंभु shankar=शंकर shantanu=शांतनु shanti=शांति sharad=शरद sharda=शारदा
sharmila=शर्मिला shashank=शशांक shashi=शशि shastri=शास्त्री shaurya=शौर्य sheela=शीला sheetal=शीतल shefali=शेफ़ाली
sheikh=शेख़ shekhar=शेखर shekhawat=शेखावत shetty=शेट्टी shikha=शिखा shilpa=शिल्पा shilpi=शिल्पी shimla=शिमला shinde=शिंदे
shirin=शिरीन shital=शीतल shiv=शिव shivaji=शिवाजी shivam=शिवम shivangi=शिवांगी shivani=शिवानी shobha=शोभा shraddha=श्रद्धा
shree=श्री shreya=श्रेया shri=श्री shridhar=श्रीधर shrikant=श्रीकांत shrinivas=श्रीनिवास shrivastava=श्रीवास्तव shroff=श्रॉफ़
shruti=श्रुति shubham=शुभम shubhangi=शुभांगी shubhi=शुभी shukla=शुक्ला shweta=श्वेता shyam=श्याम shyama=श्यामा
siddhant=सिद्धांत siddharth=सिद्धार्थ siddhesh=सिद्धेश siddhi=सिद्धि siddiqui=सिद्दीक़ी sidhu=सिद्धू siliguri=सिलीगुड़ी
simmi=सिम्मी simran=सिमरन singhal=सिंघल singhania=सिंघानिया sinha=सिन्हा sisodia=सिसोदिया sita=सीता smita=स्मिता
smriti=स्मृति sneha=स्नेहा snehal=स्नेहल soham=सोहम sohan=सोहन solanki=सोलंकी som=सोम somani=सोमानी somnath=सोमनाथ sonal=सोनल
sonali=सोनाली sonam=सोनम soni=सोनी sonia=सोनिया sonika=सोनिका sonipat=सोनीपत sonu=सोनू sourabh=सौरभ sourav=सौरव
sridhar=श्रीधर srikanth=श्रीकांत srinagar=श्रीनगर srinivas=श्रीनिवास srivastava=श्रीवास्तव subhash=सुभाष subodh=सुबोध
subramaniam=सुब्रमण्यम subramanian=सुब्रमण्यम sudarshan=सुदर्शन sudesh=सुदेश sudha=सुधा sudhanshu=सुधांशु sudheer=सुधीर
sudhir=सुधीर suhana=सुहाना suhas=सुहास sujata=सुजाता sujeet=सुजीत sujit=सुजीत sukanya=सुकन्या sukhdev=सुखदेव
sukhwinder=सुखविंदर sulekha=सुलेखा suman=सुमन sumit=सुमित sumitra=सुमित्रा sunaina=सुनैना sundar=सुंदर sunder=सुंदर
sunil=सुनील sunita=सुनीता suparna=सुपर्णा supriya=सुप्रिया surabhi=सुरभि suraj=सूरज surat=सूरत surbhi=सुरभि surekha=सुरेखा
surendra=सुरेंद्र suresh=सुरेश suri=सूरी surinder=सुरिंदर surya=सूर्य sushant=सुशांत sushil=सुशील sushila=सुशीला sushma=सुषमा
sushmita=सुष्मिता suyash=सुयश swami=स्वामी swamy=स्वामी swapnil=स्वप्निल swara=स्वरा swati=स्वाति sweta=श्वेता
tabassum=तबस्सुम tahir=ताहिर talwar=तलवार tandon=टंडन tanmay=तन्मय tanu=तनु tanuja=तनुजा tanveer=तनवीर tanvi=तन्वी
tanya=तान्या tapan=तपन tara=तारा tarun=तरुण taruna=तरुणा tata=टाटा tejas=तेजस tejasvi=तेजस्वी tejaswini=तेजस्विनी
tejpal=तेजपाल telangana=तेलंगाना tendulkar=तेंदुलकर thakur=ठाकुर thane=ठाणे thapa=थापा thapar=थापर tirupati=तिरुपति
tiwari=तिवारी tomar=तोमर trilok=त्रिलोक tripathi=त्रिपाठी tripti=तृप्ति trisha=तृषा trivedi=त्रिवेदी trupti=तृप्ति tuli=तुली
tulsi=तुलसी tushar=तुषार tyagi=त्यागी udaipur=उदयपुर uday=उदय ujjain=उज्जैन ujjwal=उज्ज्वल uma=उमा umesh=उमेश
upadhyay=उपाध्याय upendra=उपेंद्र uppal=उप्पल urmila=उर्मिला urvashi=उर्वशी usha=उषा utkarsh=उत्कर्ष uttam=उत्तम uttar=उत्तर
uttarakhand=उत्तराखंड vadodara=वडोदरा vaibhav=वैभव vaidya=वैद्य vaishali=वैशाली vaishnavi=वैष्णवी vaishno=वैष्णो
vajpayee=वाजपेयी vandana=वंदना vanita=वनिता vansh=वंश vanshika=वंशिका varanasi=वाराणसी varma=वर्मा varsha=वर्षा varun=वरुण
vasant=वसंत vashisht=वशिष्ठ vasudev=वासुदेव vasudha=वसुधा vedant=वेदांत veena=वीना veer=वीर veerendra=वीरेंद्र venkat=वेंकट
venkatesh=वेंकटेश vibha=विभा vibhor=विभोर vidhi=विधि vidhya=विद्या vidya=विद्या vidyut=विद्युत vijay=विजय vijaya=विजया
vijayawada=विजयवाड़ा vijendra=विजेंद्र vikas=विकास vikram=विक्रम vikrant=विक्रांत vimal=विमल vimla=विमला vinay=विनय
vineet=विनीत vineeta=विनीता vinit=विनीत vinita=विनीता vinod=विनोद vipin=विपिन vipul=विपुल viraj=विराज virat=विराट viren=वीरेन
virendra=वीरेंद्र visakhapatnam=विशाखापत्तनम vishakha=विशाखा vishal=विशाल vishnu=विष्णु vishwajeet=विश्वजीत
vishwanath=विश्वनाथ vishwas=विश्वास vivek=विवेक vora=वोरा vrinda=वृंदा vrindavan=वृंदावन vrushali=वृषाली vyas=व्यास
wadhwa=वाधवा walia=वालिया waseem=वसीम wasim=वसीम yadav=यादव yamini=यामिनी yamuna=यमुना yash=यश yashika=यशिका yashoda=यशोदा
yashpal=यशपाल yashwant=यशवंत yatin=यतिन yogendra=योगेंद्र yogesh=योगेश yogita=योगिता yusuf=यूसुफ़ yuvraj=युवराज zaheer=ज़हीर
zakir=ज़ाकिर zaveri=ज़वेरी zeenat=ज़ीनत zoya=ज़ोया zubair=ज़ुबैर
dharmesh=धर्मेश alpesh=अल्पेश panchal=पांचाल akhtar=अख़्तर sadhu=साधु shubhman=शुभमन jhanvi=जान्हवी janhvi=जान्हवी
gavaskar=गावस्कर madhepura=मधेपुरा bhuvi=भुवि bhupinder=भूपिंदर lakhvinder=लखविंदर tilak=तिलक khem=खेम bhagwan=भगवान bhagwandas=भगवानदास aarushi=आरुषि arushi=आरुषि
dharmender=धर्मेंद्र jitender=जितेंद्र rajender=राजेंद्र surender=सुरेंद्र virender=वीरेंद्र mahender=महेंद्र narender=नरेंद्र
rohtas=रोहतास hardik=हार्दिक jagmohan=जगमोहन bimla=बिमला kailashchand=कैलाशचंद vidyasagar=विद्यासागर subramanya=सुब्रमण्य sukumar=सुकुमार dinanath=दीनानाथ manjit=मनजीत kesar=केसर bhanwar=भँवर udit=उदित
darpan=दर्पण kripal=कृपाल tanishq=तनिष्क tanishk=तनिष्क vihaan=विहान kiara=कियारा myra=मायरा anvi=अन्वी mannat=मन्नत inaya=इनाया bhadoria=भदौरिया bhadauria=भदौरिया chandel=चंदेल tanwar=तंवर sengar=सेंगर
kushwaha=कुशवाहा prajapat=प्रजापत gehlot=गहलोत bishnoi=बिश्नोई katiyar=कटियार nautiyal=नौटियाल uniyal=उनियाल mondal=मंडल adhikari=अधिकारी kamath=कामत shenoy=शेनॉय omkareshwar=ओंकारेश्वर
john=जॉन david=डेविड peter=पीटर thomas=थॉमस george=जॉर्ज joseph=जोसेफ़ mary=मैरी maria=मारिया michael=माइकल robert=रॉबर्ट james=जेम्स daniel=डेनियल samuel=सैमुअल simon=साइमन anthony=एंथनी
sharma=शर्मा verma=वर्मा kumar=कुमार singh=सिंह gupta=गुप्ता delhi=दिल्ली noida=नोएडा singhaniya=सिंघानिया
bhagirath=भगीरथ chintamani=चिंतामणि damodar=दामोदर falguni=फाल्गुनी kalawati=कलावती kalavati=कलावती mukta=मुक्ता rukhsar=रुख़सार sharvari=शर्वरी triveni=त्रिवेणी urvi=उर्वी
vasanti=वासंती maniram=मनीराम nagendra=नागेंद्र pushpraj=पुष्पराज guddu=गुड्डू chotu=छोटू chhotu=छोटू tinku=टिंकू pinky=पिंकी dolly=डॉली babu=बाबू chahar=चाहर bhati=भाटी khatik=खटीक
jatav=जाटव paswan=पासवान manjhi=मांझी munda=मुंडा sukhram=सुखराम nathuram=नाथूराम
""".split())

# Names that are also everyday words: read as names only when written with a capital letter ("Ram ji", not "ram").
TITLE_NAMES = {"Ram": "राम", "Das": "दास", "Gill": "गिल", "Milan": "मिलन", "Pant": "पंत", "Kale": "काले"}

# Pieces that names are built from: Aman + deep, Mohan + lal, Kunal + ji.
_FIRST = dict(p.split("=") for p in """
ram=राम har=हर man=मन gur=गुर jag=जग nav=नव kul=कुल sat=सत bal=बल dhan=धन jas=जस sukh=सुख raj=राज dev=देव shiv=शिव hari=हरि
jai=जय jay=जय om=ओम vish=विश sri=श्री shri=श्री shree=श्री maha=महा chandra=चंद्र surya=सूर्य indra=इंद्र bhag=भाग yash=यश
rup=रूप roop=रूप karm=कर्म dharm=धर्म prabh=प्रभ kiran=किरण lakh=लख bir=बीर veer=वीर kirpal=कृपाल gopi=गोपी ravi=रवि love=लव nand=नंद kishori=किशोरी mool=मूल gaj=गज tara=तारा jaya=जया
""".split())
_LAST = dict(p.split("=") for p in """
deep=दीप dip=दीप preet=प्रीत jeet=जीत jit=जीत meet=मीत want=वंत wanti=वंती raj=राज pal=पाल lal=लाल nath=नाथ dev=देव das=दास
ram=राम kumar=कुमार kumari=कुमारी singh=सिंह chand=चंद charan=चरण sharan=शरण mohan=मोहन gopal=गोपाल kishore=किशोर kishor=किशोर
krishna=कृष्ण prakash=प्रकाश prasad=प्रसाद shankar=शंकर narayan=नारायण nandan=नंदन bhushan=भूषण vir=वीर veer=वीर bir=बीर
rani=रानी devi=देवी bai=बाई bala=बाला lata=लता shree=श्री shri=श्री swaroop=स्वरूप swarup=स्वरूप murti=मूर्ति ratan=रतन
avatar=अवतार avtar=अवतार inder=िंदर winder=विंदर kaur=कौर pur=पुर nagar=नगर garh=गढ़ ganj=गंज ji=_जी bhai=_भाई bhaiya=_भैया ben=बेन nam=नाम sagar=सागर lakshmi=लक्ष्मी laxmi=लक्ष्मी jot=जोत
""".split())
# endings that show a word is an Indian name even when its first part is not known
_ENDINGS = [("preet", "प्रीत"), ("deep", "दीप"), ("jeet", "जीत"), ("endra", "ेंद्र"), ("inder", "िंदर"), ("nagar", "नगर"),
            ("puram", "पुरम"), ("abad", "ाबाद"), ("garh", "गढ़"), ("ganj", "गंज"), ("wala", "वाला"), ("walia", "वालिया"),
            ("wal", "वाल"), ("pur", "पुर"), ("pura", "पुरा"), ("aram", "ाराम"), ("kar", "कर"), ("eshwar", "ेश्वर"), ("eswar", "ेश्वर"), ("esh", "ेश"), ("anshu", "ांशु"),
            ("ansh", "ांश"), ("kumar", "कुमार"), ("nath", "नाथ"), ("swamy", "स्वामी"), ("swami", "स्वामी"), ("bhai", "भाई")]
_NOT_NAMES = set("""refresh afresh enmesh thresh rethresh withdrawal withdrawals renewal avowal disavowal bestowal
hardhat aardvark bazaar kebaab colander cylinder tinder cinder hinder flinder grinder binder finder winder minder reminder remainder
""".split())
# spellings English does not use: bh, dh, jh or kh before a vowel, chh, aa
_INDIAN_SPELLING = re.compile(r"^(?:bh|dh|jh|kh)|(?:bh|dh|jh|kh)(?=[auwryvmn]|$)|chh|aa")


def known_name(word: str) -> str | None:
    """The Hindi spelling of a listed name, or of one built from known pieces (Amandeep, Kunalji)."""
    if word in TITLE_NAMES:
        return TITLE_NAMES[word]
    w = word.lower()
    if w in NAMES:
        return NAMES[w]
    for i in range(2, len(w) - 1):
        first, last = _FIRST.get(w[:i]) or NAMES.get(w[:i]), _LAST.get(w[i:])
        if first and last and not (w[i:] == "ben" and w[:i] in _FIRST and w[:i] not in NAMES):
            return first + last.replace("_", " ")
    return None


def indian_ending(word: str) -> tuple[str, str] | None:
    """(beginning, Hindi ending) for a word shaped like an Indian name: Tejendra -> ("tej", "ेंद्र")."""
    w = word.lower()
    if w not in _NOT_NAMES and not w.endswith(("finder", "binder", "minder", "grinder")):
        for end, deva in _ENDINGS:
            if w.endswith(end) and len(w) - len(end) >= (3 if len(end) < 4 else 2) and re.search("[aeiou]", w[:-len(end)]):
                return w[:-len(end)], deva
    return None


def indian_spelling(word: str) -> bool:
    w = word.lower()
    return len(w) > 3 and w not in _NOT_NAMES and bool(_INDIAN_SPELLING.search(w))
