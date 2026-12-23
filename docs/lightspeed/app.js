/* One dot = one company or one app. Positions are computed on the GPU from the dot's number and the scroll position. */
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
const Q=new URLSearchParams(location.search),REDUCED=matchMedia('(prefers-reduced-motion:reduce)').matches;
const NC=763830,NA=384022;
const WHY=[['kept',183,'Kept. These fit something you\u2019ve said you want.'],
['Copies of a bigger app',537,'Astrology, stranger chat, short dramas and dating clones with nothing new in them.'],
['Simple utilities',498,'Calculators, trackers and utilities. Useful, but not a company.'],
['Built for businesses',417,'The customer is a shop, a school or an office, not a person.'],
['One city, one shop',390,'A local grocery, salon or cab app.'],
['Loans, banks and brokers',310,'Finance apps that sit outside the consumer thesis.'],
['A brand\u2019s own shop',240,'A clothing, skincare or food brand selling through its own app.'],
['Rivals of a company you own',229,'Same user, same job as something you already own.'],
['Made by a big company',189,'A second app from a large or listed firm.'],
['Coaching centres',166,'An app for one coaching centre, school or course seller.'],
['Faith',100,'Prayer, scripture and temple apps.'],
['Not Indian after all',20,'An Indian address, but the company is somewhere else.'],
['No longer running',6,'Shut, or not updated in a long time.']];
const DEALS=[["ShareChat","2016",0,"IIT Kanpur graduates on their first startup, from small towns"],["magicpin","2016",0,"Ex-Lightspeed venture partner and ex-Nexus VP, who met at Bain"],["Pocket FM","2018",1,"Built mobile content products at Paytm, JioSaavn, Flipkart and Grofers; IIT Kharagpur"],["Foxy","2019",0,"Four co-founders; backgrounds not disclosed"],["Apna","2019",0,"Ex-Apple"],["Uni","2020",0,"Co-founded PayU India and ran Ola Financial Services; co-founder built Ola Money Postpaid"],["Teachmint","2020",1,"IIT Bombay and IIT Delhi alumni from OYO, McKinsey, Swiggy and Roposo"],["Zolve","2021",0,"Co-founded TaxiForSure (sold to Ola for $200M); angel in 40+ startups"],["Kalam Labs","2021",0,"Three 21-year-old founders, built while still in college"],["Lio","2021",0,"Brothers; backgrounds not disclosed"],["Bhanzu","2022",0,"Founder known as the world's fastest human calculator"],["Dpanda","2022",0,"Background not disclosed"],["House of X","2022",0,"A well-known business creator with a co-founder"],["Stable Money","2023",1,"Ex-CEO of Navi Mutual Fund who earlier led Swiggy's expansion to 500+ cities"],["Stimuler","2023",0,"IIT BHU classmates on their first startup, begun in college"],["Emversity","2024",1,"Ex-COO of Unacademy"],["Sumosave","2024",0,"Background not disclosed"],["Seekho","2024",0,"IIT Kanpur friends who worked together at Kuku FM"],["Slikk","2025",0,"Former colleagues at Amazon India; CEO also worked at Perpule (acquired by Amazon)"],["Snabbit","2025",1,"Ex-chief of staff at Zepto"],["Bachatt","2025",1,"Ex-BCG partner; co-founders ex-OYO revenue head and ex-Urban Company product leader"],["Oolka","2025",1,"Ex-chief business officer at Meesho"],["Trackk","2026",0,"Three founders; began as a sub-broker app in 2021"],["SuperLiving","2026",1,"Ex-Meesho, Pocket FM and Amazon; built a startup together earlier"],["Zomint","2026",1,"Ex-product leader at Flipkart and Pine Labs; co-founder runs a finance content platform with 5M+ subscribers"]];
const LS=[["Stable Money",0,0],["Emversity",1,1],["Slikk",0,1],["Snabbit",0,1],["Bachatt",0,1],["Trackk",0,1],["SuperLiving",0,1],["Oolka",1,1],["Zomint",0,1]];
const FAIR=[["DevDham",0,0],["Mave Health",0,0],["Troovy",0,0],["SkinInspired",0,0],["Icanheal",0,0],["Ninecamp Ventures",0,0],["Lifetime Health",0,1],["Tuco",0,0],["The Health Factory",0,0],["Flent",0,0],["First Coffee",0,0],["LehLah",0,1],["Stance Health",0,0],["InnerGize",0,0],["Alienkind",0,0],["Escape Plan",0,0],["Plazza",1,1],["Frex",0,0],["Lumov Health",0,0],["NeoSapien",0,1],["The Stack",0,0],["Cent",1,1],["LNGVTY",0,0],["Foundry",0,0],["Circle",0,1]];

/* names shown on the dots */
const N92=["ProLearn", "InnerBhakti", "Pukaar AI", "MedMitra", "Pixie", "YoLearn.AI", "Dhee", "Clinikally", "Wippi", "Matiks", "Mythik", "Rebounce", "SaveSage", "SalarySe", "CoverSure", "Quick Compare", "Sevaki", "Misfits", "Hopsiko", "Currently", "Kaho", "MyMints", "Vingo", "Slayd", "AstroSure", "Omli", "Zubi", "CodeFobe", "SuperKalam", "Potli Stories", "Eduro", "Disha", "PerfectSkin", "Habuild", "Moctale", "huntt", "Zauffy", "Atrium", "Zave", "OWN", "DAZZL", "migomap", "Hopr", "Plenti", "Away AI", "Twin", "Dhol", "Zomunk", "Voxy", "Plango", "Toreta", "Lane", "Hulp", "Praan Health", "Elevate Now", "Instafix", "Vutto", "Speedioo", "Rio Health", "Propsoch", "Wedding Company", "Arva Health", "Allo Health", "Arivihan", "Lissun", "Basil", "Maasi", "Sports for Life", "EDT", "CircoLife", "UpKraft", "SuperFam", "JobsUPI", "Flent", "Stance Health", "Sukoon Unlimited", "Zanskar", "Tap Health", "IPF", "Eloquent", "Iztri", "Supernova", "Newmi", "Skillcase", "PopGamma", "ZigZu", "Mamily", "FamCare", "Nestru", "SwasthGO"];
const N13=["Habuild","ProLearn","Vingo","OWN","MedMitra","Clinikally","Omli","Misfits","Away AI","IPF","Tap Health","Arivihan"];

const GH='https://github.com/arponoth-crypto/ls-consumer-radar/blob/main/';
const SRC={t:['Next 300 million, 14 Oct','https://lsip.substack.com/p/building-for-indias-next-300-million'],o:['Oolka, 10 Dec','https://lsip.substack.com/p/partnering-with-oolka'],f:['Fintech notes, 1 Dec','https://lsip.substack.com/p/india-fintech-field-notes'],s:['SuperLiving memo, 29 Oct','https://lsip.substack.com/p/the-investment-memo-superliving'],h:['AI health, 11 Dec','https://lsip.substack.com/p/indias-ai-health-opportunity-starts'],a:['Agentic internet, 10 Nov','https://lsip.substack.com/p/the-agentic-internet-needs-a-new'],c:['TechCrunch, 24 Sep','https://techcrunch.com/2026/09/24/lightspeed-targets-250m-for-new-india-fund-focusing-on-early-stage-ai/']};
/* the questions each company was read against: question, source, my own reading? */
const ASK=[['Can you say the user\u2019s problem without naming the product?','t'],['Was it built for this user, not translated from a premium app?','t'],['Does the price suit money that comes in daily or weekly?','t'],['Does it do the job, or only tell you about it?','o'],['Is it far better at one thing for one group of people?','f'],['Are 3 in 10 people still using it after six months?','t'],['Would it survive a free ChatGPT or Gemini doing the same?','s'],['If it goes wrong, is someone responsible?','h'],['Do the users pay, or do the ads?','a',1],['Is there a cheap way in, through people the user trusts?','t'],['Are the founders close to customers, and fast?','s'],['Is it still at seed or Series A?','c',1]];
/* the 25 deals, sorted five ways. Order of codes follows DEALS. */
const CUTS=[
 {q:'Who started it?',a:'Nine came from a senior job at a consumer company. Only two had founders who\u2019d sold a company before.',g:[['A senior job at a consumer company',['Pocket FM','Teachmint','Stable Money','Emversity','Snabbit','Bachatt','Oolka','SuperLiving','Zomint']],['Had worked in that industry',['Bhanzu','House of X','Seekho','Slikk']],['First-time founders',['ShareChat','Kalam Labs','Stimuler']],['Had sold a company',['Uni','Zolve']],['Investor, or big tech',['magicpin','Apna']],['Couldn\u2019t find out',['Foxy','Lio','Dpanda','Sumosave','Trackk']]]},
 {q:'When did you come in?',a:'19 of 25 at seed or before. So I have to find companies while they\u2019re tiny.',g:[['Seed or before',['Pocket FM','Apna','Uni','Teachmint','Zolve','Kalam Labs','Lio','Bhanzu','Dpanda','House of X','Stable Money','Stimuler','Emversity','Sumosave','Slikk','Bachatt','Oolka','Trackk','Zomint']],['Series A',['ShareChat','magicpin','Foxy','Seekho','SuperLiving']],['Series B',['Snabbit']]]},
 {q:'Who is it for?',a:'Ten are for smaller towns, Indian languages or tighter budgets.',g:[['Smaller towns, Indian languages, tighter budgets',['ShareChat','Pocket FM','Apna','Teachmint','Lio','Emversity','Sumosave','Seekho','Bachatt','SuperLiving']],['Big cities',['magicpin','Dpanda','Snabbit','Zomint']],['Gen Z',['Foxy','Slikk','Trackk']],['Almost everyone',['Uni','Stable Money','Oolka']],['Children',['Kalam Labs','Bhanzu']],['Outside India too',['Zolve','Stimuler']],['Creators',['House of X']]]},
 {q:'How does it make money?',a:'Money apps and subscriptions are 13 of the 25.',g:[['Fees on loans, cards or savings',['Uni','Zolve','Stable Money','Bachatt','Oolka','Trackk','Zomint']],['Subscription or paid classes',['Pocket FM','Kalam Labs','Bhanzu','Stimuler','Seekho','SuperLiving']],['Marketplace',['magicpin','Foxy','Apna','Dpanda']],['Runs the service itself',['Emversity','Slikk','Snabbit']],['Platform',['ShareChat','House of X']],['Software',['Teachmint','Lio']],['Own shops',['Sumosave']]]},
 {q:'How many are AI companies?',a:'Three, all since 2023. Your next fund is reported to be about AI, so I expect more.',g:[['AI is the product',['Stimuler','Oolka','SuperLiving']],['AI helps',['Slikk','Zomint']],['No AI when you invested',['ShareChat','magicpin','Pocket FM','Foxy','Apna','Uni','Teachmint','Zolve','Kalam Labs','Lio','Bhanzu','Dpanda','House of X','Stable Money','Emversity','Sumosave','Seekho','Snabbit','Bachatt','Trackk']]]}];
/* eight months before Lightspeed\u2019s deal was announced: name, stage 0-3, what was public */
const BENCH=[['Emversity',0,'Not a company yet. The founder left Unacademy a week later.',0],['Bachatt',0,'Not a company yet',0],['Stable Money',0,'Not a company yet',0],['Slikk',1,'Three months old, no app',0],['Zomint',1,'Ten months old, no app',0],['Snabbit',2,'App three weeks old',1],['SuperLiving',2,'App eight months old, but I couldn\u2019t find a number',1],['Stimuler',3,'10,000+ installs, five months before',2,10000],['Trackk',3,'10,000+ installs, nine months before',2,10000],['Oolka',3,'10,000+ installs, fourteen months before',2,10000],['Seekho',3,'1,000,000+ installs, seventeen months before',2,1000000]];
/* a working day with it: when, what, where it stands, already running */
const DAY=[['Overnight','Reads the app stores, funding news and stories about senior people leaving.','Works today',1],['9 am','Sends five names to Slack, each with a reason and a link. Leaves out anyone you\u2019ve already met.','I\u2019d build this'],['Before a call','Answers the twelve questions on one page: founders, price, reviews, rivals, clashes. I\u2019ve done it for 92.','Works today',1],['After a call','Files my notes in your CRM with the reason for a yes or a no. If that reason stops being true, the company comes back.','I\u2019d build this'],['Mondays','Flags apps whose ratings or installs jumped in a week.','Ready',1],['Every month','Reads new reviews of the companies you own, and lists new rivals.','I\u2019d build this']];
/* "Show the working" sheets */
const WORK={
read:['How I took the deals apart',[
 {p:'25 Indian consumer deals, from ShareChat in 2016 to Zomint in 2026. For each one: the round you first joined, who started it, who it\u2019s for, how it earns, and what was public at the time.'},
 {h:'How the first version of the tool scored a company',t:[['Founder\u2019s background','25'],['Speed of traction','20'],['Timing of the last round','15'],['Who it serves','15'],['A new category, not a copy','10'],['An app or platform, not a brand','10'],['AI','5']],f:'Out of 100. I weighted it by what the 25 deals had in common.'},
 {h:'What I can\u2019t promise',p:'That the list is complete. Some deals never got a press story and only show up on a partner\u2019s page.'}],
 [['The 25 deals, with sources','data/lightspeed_deals.csv'],['The scoring rules','rubric.yaml']]],
want:['What else you\u2019ve said',[
 {h:'What you say you want',t:[['Health','Conditions that don\u2019t go away. AI every day, doctors for trust, at about a tenth of the usual cost.','h'],['Money','Help choosing, insurance, and advice for the middle class.','f'],['Education','Harsha Kumar says you\u2019re still looking.','a'],['The next 300 million','Voice before typing, help from a person, sold through someone they trust.','t']]},
 {h:'What you doubt',t:[['AI doctors for one-off illness','You don\u2019t think it works here.','h'],['Video consultations','It takes about six to earn back the cost of a customer.','h'],['Apps that only remind or advise','A free chatbot does much of this already.','h'],['Finance super apps','Indian users have resisted them.','f'],['Ads inside AI agents','A quick way to lose trust.','a']]},
 {h:'Two of the twelve are my own reading',p:'Kumar said ads inside agents cost trust; I stretched that to \u201cusers should pay\u201d. The fund is reported to be early stage; I drew the line at Series A.'},
 {p:'Nobody outside can see month-six numbers. I used written reviews to see who talks about coming back.'}],
 [['The twelve questions, with sources','data/questions.csv'],['The shorter list the daily tool uses','thesis.yaml']]],
people:['How I followed people',[
 {t:[['1,751','headlines about senior people leaving, June 2023 onwards'],['285','names shared by three or fewer company directors. Common names can\u2019t be traced safely.'],['49','looked up in the company register, one at a time'],['25','now a director of a company registered since 2023']]},
 {h:'Do resignation letters help?',p:'Listed companies have to file them. I read 74 from consumer internet companies. Four mention a new venture.'},
 {h:'Do people mean it when they say it?',t:[['Said they\u2019d start something','9 of 13 did'],['Gave another reason','3 of 33 did']],f:'From 142 senior exits I traced.'},
 {h:'What I leave out',p:'If a founder hasn\u2019t announced their company, it isn\u2019t on this page or in the code.'}],
 [['The exits I traced','data/exits_study.csv'],['The code that reads the filings','lsradar/collectors/filings.py']]],
miss:['Why following people wasn\u2019t enough',[
 {t:[['9 of your recent deals','2 found in time'],['25 startups picked from funding round-ups','2 found in time']]},
 {p:'It found Oolka and Emversity, whose founders had left big jobs that made the news. Most founders never make a headline before they start, so a list of names can\u2019t find them.'}],
 [['Every company I tested','data/recall_test.csv']]],
cut:['What came out at this step',[
 {t:[['763,830','every company registered in India since January 2023'],['462,810','after the industry code. It\u2019s part of every company number, so farms, factories and builders come out here.'],['428,087','after one-person companies'],['357,142','after names that give it away']]},
 {p:'When a code or a name could go either way, it stayed. It\u2019s cheaper to carry a wrong company forward than to lose a right one.'}],
 [['The full run, in numbers','data/funnel.json']]],
apps:['How I read two app stores',[
 {t:[['App Store','351,983','Apple publishes a list of its apps for search engines. I kept everything sold in India and created since January 2023, then asked Apple who sells each one.'],['Google Play','32,039','It lists about 44 lakh apps, too many to open. I read the ones that share a name with a company still on my list.']]},
 {p:'No paid data and no paid API. It ran on free GitHub machines, at the pace each site allows.'}],
 [['The App Store reader','lsradar/appcensus.py'],['The Google Play reader','lsradar/playlist.py']]],
indian:['How I decided an app is Indian',[
 {t:[['App Store','24,607','The seller is a private limited company or an LLP, and not one from Pakistan, Sri Lanka, Nepal or Bangladesh.'],['Google Play','12,924','The developer gives an address in India.']]},
 {h:'Who this misses',p:'An Indian founder who publishes under their own name, or through a company in the US.'}],
 [['The rule in code','lsradar/appcensus.py']]],
users:['What counts as real users',[
 {t:[['App Store','10 ratings or more'],['Google Play','50 ratings or more, or 3,000 installs']]},
 {h:'What a rule took out first',p:'Loan apps, reward and betting apps, video chat with strangers, wallpapers and file tools, apps for staff or dealers, religious texts, and coaching centres.'},
 {h:'That last rule was a mistake',p:'It threw out the company I ended up choosing, because the app\u2019s name has the word \u201cClasses\u201d in it. I found out when the same company came in through funding news. Then I went back and had every Google Play app that rule had cut read again.'}],
 [['The full run, in numbers','data/funnel.json']]],
fit:['How 3,285 apps were read',[
 {p:'I had Claude read the name and description of every app against what you\u2019ve published, and give a reason for every no. The reasons are the rows on this step.'},
 {h:'Rivals came out too',p:'229 apps do the same job for the same person as a company you already own. A fund rarely backs both.'},
 {h:'What reading can\u2019t tell you',p:'A description is what a company says about itself. So nothing here was picked. The 183 only earned a proper look.'}],
 [['Which companies count as rivals, and why','conflicts.yaml']]],
kept:['Why three lists',[
 {t:[['183','apps','For anything people download'],['25','people who left','For companies with no app yet'],['26','funding news','For companies another investor already found: 765 early funding stories, 344 that looked consumer, 26 worth researching']]},
 {p:'Every list misses something. Emversity had no app I could find before its round. Its founder leaving Unacademy was in the news.'}],
 [['Funding headlines I read','data/funding_headlines.csv']]],
research:['How each company was scored',[
 {p:'Claude gathered the facts on each one from public pages, with a link for every claim. Then the same twelve questions. Two points for yes, one for partly, none for no. If nothing public answered a question, it didn\u2019t count, so a company was never marked down for being quiet.'},
 {h:'Why good companies still came out',t:[['Clash','The strongest business I found sells to the same person as SuperLiving.'],['Too late','Already past Series A.'],['Rented','Runs on somebody else\u2019s AI, with no sign of revenue.'],['Shrinking','One company\u2019s own customer count had gone down.']]}],
 [['The twelve questions, with sources','data/questions.csv']]],
reviews:['What the reviews changed',[
 {t:[['A kids\u2019 app','4 in 10 gave one or two stars. The app often couldn\u2019t hear the child.'],['A health service','A third did. Orders came late or never came.'],['A meetup app','Half did. Login codes and support.'],['The one I chose','316 of 340 gave four or five.']],f:'Written Google Play reviews, up to about 300 for each company.'},
 {p:'The kids\u2019 app was in the lead until then.'}],[]],
one:['What I\u2019d ask before investing',[
 {t:[['How many people have paid?','Not signed up. Paid.'],['How many paid twice?','That\u2019s the number I can\u2019t see from outside.'],['How much of the revenue is one-off?','Some of it may not come back next year.'],['Would it clash with a company you own?','You\u2019d know better than me.']]},
 {p:'If the first two answers are bad, I\u2019d change my mind.'}],[]],
bench:['How early, and how big',[
 {h:'Could a company even be found that early?',t:[['6 of 10','of your deals were on the company register more than eight months before their first funding news'],['8 of 10','had an app out before that news'],['11 months','the middle of the ten, from registration to first funding news']]},
 {t:[['Trackk','46 months'],['Seekho','30'],['Oolka','23'],['Zomint','18'],['Snabbit','12'],['SuperLiving','10'],['Emversity','7'],['Slikk','5'],['Stable Money','4'],['Bachatt','3']],f:'Months on the register before the first funding news, which can be earlier than your own deal.'},
 {h:'How I checked the install numbers',p:'The Internet Archive keeps old copies of Google Play pages. For each deal I took a copy saved as close as I could get to the eight-month mark. Some gaps are wide, so every row says how far off it is.'},
 {h:'What it says about my cutoff',t:[['Lowest number I found','10,000+ installs'],['My cutoff','3,000 installs, or 50 ratings'],['If I\u2019d used 10,000','The Google Play list would have halved, from 952 apps to 481']]},
 {p:'I picked my cutoff first and checked it against this afterwards. I kept the lower one. A company that will be at 10,000 next month is the one worth finding.'},
 {h:'What it says about the whole idea',p:'Five of the eleven had nothing to install eight months out. No traction rule finds those. The only early sign was a person leaving a job, which is why I kept that list too.'}],
 [['The saved pages, with links','data/timemachine.csv'],['Dates for each deal','data/lead_time.csv']]],
test:['How the test works',[
 {t:[['Eight months before','4 of 9','4 of 25'],['Any time before the first funding news','8 of 9','6 of 25']],f:'Your deals on the left, the 25 others on the right.'},
 {h:'Why eight months',p:'By the time a deal is announced, the investor has known the company for months. SuperLiving\u2019s founder said almost eight. If I find a company after that, I\u2019m late.'},
 {h:'A trace isn\u2019t the same as passing',p:'Of the four, Trackk and Oolka had public install numbers that clear my bar in time. SuperLiving probably did, but there\u2019s no saved page from that month. Snabbit\u2019s app was three weeks old, so it would have shown up and not passed yet.'},
 {h:'Why it misses the rest',p:'Emversity by a week. The other four had no app. Of the 25, ten have no app I could find even today: caf\u00e9s, clothes, food brands.'},
 {h:'What this doesn\u2019t prove',p:'Finding a company in time isn\u2019t the same as picking it.'}],
 [['Every company in the test','data/recall_test.csv'],['Dates for each deal','data/lead_time.csv']]],
desk:['How I\u2019d plug it in',[
 {h:'What your data would fix',t:[['When you really start talking','Your calendar and CRM would replace my eight months, which comes from one founder.'],['What good looks like','Retention from decks and data rooms, in place of reviews.'],['Who you\u2019ve passed on, and why','It stops bringing you names you know. It also shows me where I\u2019d have disagreed with you.'],['Who you know','It can find the person who could introduce us.']]},
 {h:'The first month',t:[['Week 1','Sit with the team and see how you find and track companies now.'],['Week 2','Connect it to your CRM, read only.'],['Week 3','Start the morning list. Everyone marks each name useful or not.'],['Week 4','Check its names against what the team found without it.']]},
 {h:'If it doesn\u2019t help',p:'If it hasn\u2019t found a single company you\u2019d have missed, I\u2019d change it or drop it.'},
 {h:'Who decides',p:'Small agents, one job each: one reads, one checks, one writes the page. A person makes every decision and sends every message.'},
 {h:'Have I done this before?',p:'Yes, for FourFrontAI\u2019s clients. I connected voice agents and automations to their CRMs and dashboards.'}],
 [['The daily job','.github/workflows/daily.yml'],['The Monday check','lsradar/weekly.py']]]};

const STEPS=[[763830,'companies registered since January 2023','cut'],[357142,'could be a consumer company','cut'],[384022,'apps checked on the App Store and Google Play','apps'],[37531,'made by Indian companies','indian'],[3285,'consumer apps that people use','users'],[183,'fit what you say you want, plus 51 from people leaving and funding news','fit'],[92,'researched one at a time','research'],[13,'whose customer reviews I went through','reviews'],[1,'in my memo','one']];

/* ---------- layout ---------- */
let W=0,H=0,D=1,mob=false,beats=[],KF=[],total=0;
const R={};
const lat=(n,r,o={})=>({t:2,n,r,a:1,m:o.m||60,z:1,k:.62,...o});
function rects(){
  const L=mob?W*.06:W*.43,Rr=mob?W*.94:W-Math.max(20,Math.min(110,W*.04))-64,T=mob?H*.2:H*.12,B=mob?H*.5:H*.9;
  R.full=[0,0,W,H];R.reg=[L,T,Rr-L,B-T];
  R.strip=[L,T,Math.max(16,(Rr-L)*.07),B-T];
  R.right=R.reg;
  const c=(w,h)=>{const s=Math.min((Rr-L)/w,(B-T)/h);return[L+((Rr-L)-w*s)/2,T+((B-T)-h*s)/2,w*s,h*s]};
  R.box=c(1,1);R.kept=mob?R.reg:[L,T,(Rr-L)*.62,B-T];
  R.door=mob?[L,B+8,(Rr-L)*.6,40]:[L+(Rr-L)*.72,T+(B-T)*.26,(Rr-L)*.2,(B-T)*.4];
  R.row=mob?c(4,3.4):[L,T+(B-T)*.18,Rr-L,(B-T)*.82];R.one=c(1,1);
}
function scenes(){
  rects();
  const full=lat(NC,R.full,{k:.6}),fx={t:0,n:1e9,a:1},dust={t:1,n:1e9,a:1},none=lat(0,R.full,{a:0});
  const zoom={...full,z:mob?420:760};
  const row=R.reg[3]/WHY.length,sp=Math.min(row/7.6,(R.reg[2]-(mob?172:Math.max(230,Math.min(W,H*1.78)*.165)))/90);
  R.bins={x:R.reg[0]+(mob?172:Math.max(230,Math.min(W,H*1.78)*.165)),y:R.reg[1],row,sp};
  const S={fx,dust,none,full,zoom,
    cut:lat(357142,R.reg,{k:.6}),strip:lat(357142,R.strip,{k:.6,a:.8}),
    door:lat(51,R.door,{m:15,k:.5}),
    p1:lat(1751,R.reg,{k:.46}),p2:lat(285,R.reg,{k:.4,m:20}),p3:lat(49,R.reg,{k:.34,m:30}),p4:lat(25,R.box,{k:.34,m:40}),
    a0:lat(NA,R.right,{k:.6}),a1:lat(37531,R.right,{k:.6}),a2:lat(3285,R.right,{k:.56}),a1d:lat(37531,R.right,{k:.6,a:.07}),strip0:lat(357142,R.strip,{k:.6,a:0}),
    bins:{t:3,n:3285,a:1,z:1,k:.74,m:9,r:[R.bins.x,R.bins.y,R.bins.row,R.bins.sp]},
    m183:lat(183,R.kept,{k:.5,m:26}),m92:mob?lat(92,R.reg,{k:.44,m:34}):{t:4,n:92,r:R.reg,a:1,m:Math.max(8,H*.013),z:1,k:.5,cols:5},m13:mob?lat(13,R.row,{k:.42,m:74}):{t:4,n:13,r:R.row,a:1,m:H*.05,z:1,k:.5,cols:2},m1:lat(1,R.one,{k:.34,m:mob?110:210})};
  const K=(b,q,c,a,n,u,o={})=>({b,q,c:S[c],a:S[a],n,u,g:0,s:1,...o});
  KF=[
   K('start',0,'fx','fx',0,''),K('start',.3,'fx','fx',0,''),
   K('read',0,'dust','none',0,''),K('read',.55,'dust','none',0,''),K('want',0,'dust','none',0,''),K('want',.55,'dust','none',0,''),
   K('people',0,'dust','p1',1751,'headlines about senior people leaving'),K('people',.2,'dust','p1',1751,'headlines about senior people leaving'),
   K('people',.34,'dust','p2',285,'names rare enough to look up safely'),K('people',.44,'dust','p2',285,'names rare enough to look up safely'),
   K('people',.56,'dust','p3',49,'looked up in the company register'),K('people',.64,'dust','p3',49,'looked up in the company register'),
   K('people',.76,'dust','p4',25,'people who left and now run a new company'),K('people',.86,'dust','p4',25,'people who left and now run a new company'),
   K('miss',0,'dust','none',0,''),K('miss',.5,'dust','none',0,''),
   K('flip',0,'zoom','none',1,'company',{g:1}),K('flip',.12,'zoom','none',1,'company',{g:1}),
   K('flip',.62,'full','none',763830,'companies registered in India since January 2023',{g:1,s:1.95}),K('flip',.72,'full','none',763830,'companies registered in India since January 2023',{g:1,s:1.95}),
   K('cut',0,'cut','none',357142,'could be a consumer company'),K('cut',.45,'cut','none',357142,'could be a consumer company'),
   K('apps',0,'strip0','a0',384022,'apps checked on the App Store and Google Play',{j:1}),K('apps',.45,'strip0','a0',384022,'apps checked on the App Store and Google Play'),
   K('indian',0,'strip0','a1',37531,'apps made by Indian companies'),K('indian',.45,'strip0','a1',37531,'apps made by Indian companies'),
   K('bench',0,'strip0','a1d',37531,'apps made by Indian companies'),K('bench',.55,'strip0','a1d',37531,'apps made by Indian companies'),
   K('users',0,'strip0','a2',3285,'consumer apps that people use'),K('users',.45,'strip0','a2',3285,'consumer apps that people use'),
   K('fit',0,'none','bins',183,'apps that fit'),K('fit',.6,'none','bins',183,'apps that fit'),
   K('kept',0,'door','m183',183,'apps that fit, plus 51 more companies'),K('kept',.5,'door','m183',183,'apps that fit, plus 51 more companies'),
   K('research',0,'none','m92',92,'companies researched'),K('research',.45,'none','m92',92,'companies researched'),
   K('reviews',0,'none','m13',13,'companies whose reviews I went through'),K('reviews',.45,'none','m13',13,'companies whose reviews I went through'),
   K('one',0,'none','m1',1,'company, in my memo'),K('one',.94,'none','m1',1,'company, in my memo'),K('one',.955,'dust','none',0,'',{g:1}),
   K('test',0,'dust','none',0,'',{g:1}),K('test',.55,'dust','none',0,'',{g:1}),
   K('limits',0,'dust','none',0,''),K('limits',.5,'dust','none',0,''),
   K('desk',0,'dust','none',0,''),K('desk',.5,'dust','none',0,''),
   K('end',0,'fx','fx',0,''),K('end',1,'fx','fx',0,'')];
  for(const k of KF){k.i=beats.findIndex(x=>x.id===k.b);k.T=k.i+k.q}
}

/* ---------- WebGL ---------- */
const cv=$('#gl');
const gl=cv.getContext('webgl2',{antialias:false,alpha:true,premultipliedAlpha:true,powerPreference:'high-performance'});
const COMMON=`#version 300 es
precision highp float;precision highp int;
layout(location=0) in float slot;
uniform vec2 uRes;uniform float uDpr,uT,uTp,uU,uUp,uKind,uStep,uG,uZa,uZb,uBandA,uBandB,uBandOn,uLine;
uniform float uSk;uniform vec2 uMouse,uC;uniform vec3 uTilt;uniform vec4 uHole;uniform vec4 uF;
uniform vec4 uAa,uAb,uBa,uBb,uAr,uBr;uniform float uBin[14];
out vec4 vC;out float vS;
float h1(uint n){n=(n<<13U)^n;n=n*(n*n*15731U+789221U)+1376312589U;return float(n&0x7fffffffU)/2147483647.;}
vec3 hh(float id){uint i=uint(id)*3U+uint(uKind)*7919U;return vec3(h1(i+11U),h1(i*7U+101U),h1(i*13U+1009U));}
/* returns xy, size, alpha */
vec4 place(vec4 a,vec4 b,vec4 r,float id,vec3 h,float t){
  int ty=int(a.x+.5);
  if(ty==0){ /* the funnel */
    float v=pow(h.x,1.55),arm=(floor(h.y*3.)+pow(fract(h.y*3.),1.9))/3.;
    float ang=arm*6.2832+v*6.5+t*(.10+1.15*v*v);
    float rad=uF.z*(.028+.972*pow(1.-v,1.85))*(1.-.24*h.z*h.z);
    vec3 p=vec3(cos(ang)*rad,(v-.5)*uF.w+sin(ang*2.+t)*3.,sin(ang)*rad);
    float c=cos(uTilt.x),s=sin(uTilt.x);p.yz=mat2(c,s,-s,c)*p.yz;
    float pr=4.*uF.z/(4.*uF.z+p.z);
    float al=.34+.5*smoothstep(uF.z,-uF.z,p.z)+.35*v;
    if(uBandOn>.5){al*=(v>=uBandA&&v<uBandB)?1.5:.22;}
    return vec4(uF.xy+p.xy*pr,(.8+1.1*h.z*h.z+.7*v)*pr*clamp(uF.z/390.,1.,1.5),al*a.z);
  }
  if(ty==1){
    if(id*uStep>3400.)return vec4(h.xy*uRes,1.,0.);
    vec2 p=fract(h.xy+vec2(t*.004*(h.z-.4),-t*.006*(.3+h.z)))*uRes;
    return vec4(p,1.1+1.5*h.z,.30*a.z);
  }
  if(ty==3){
    int k=0;for(int i=1;i<13;i++){if(id>=uBin[i])k=i;}
    float j=id-uBin[k],col=floor(j/6.),ro=j-col*6.;
    return vec4(r.x+(col+.5)*r.w,r.y+(float(k)+.5)*r.z+(ro-2.5)*r.w,r.w*b.x,a.z);
  }
  if(ty==4){ /* a list: a dot in front of each name */
    float cl=b.w,rw=ceil(a.y/cl);return vec4(r.x+mod(id,cl)*r.z/cl+b.y*.5,r.y+(floor(id/cl)+.5)*r.w/rw,b.y,a.z);
  }
  float n=max(1.,ceil(a.y/uStep)),cols=max(1.,ceil(sqrt(n*r.z/r.w)-.001)),cell=r.z/cols;
  float rows=ceil(n/cols);if(rows*cell>r.w){cell=r.w/rows;}
  float sl=(b.z>.5)?slot:id;
  float col=mod(sl,cols),ro=floor(sl/cols);
  vec2 o=vec2(r.x+(r.z-cols*cell)*.5,r.y+(r.w-rows*cell)*.5);
  return vec4(o+vec2(col+.5,ro+.5)*cell,cell*b.x,a.z);
}
vec4 where_(float id,vec3 h,float u,float t,out float fall){
  vec4 A=place(uAa,uAb,uAr,id,h,t),B=place(uBa,uBb,uBr,id,h,t);
  float nA=uAa.y/uStep,nB=uBa.y/uStep;bool a=id<nA,b=id<nB;vec4 o;fall=0.;
  if(a&&b){float d=clamp(u*1.45-h.z*.45,0.,1.);d=d*d*(3.-2.*d);o=mix(A,B,d);
    float w=sin(d*3.14159);vec2 k=B.xy-A.xy;o.xy+=vec2(-k.y,k.x)*w*(.10+.16*(h.y-.5))*step(.5,abs(uAa.x-uBa.x)+step(.02,abs(uAa.y-uBa.y)));}
  else if(a){float d=clamp(u*1.7-h.x*.7,0.,1.);o=A;o.x+=(h.y-.5)*uRes.x*.16*d;o.y+=uRes.y*(1.25*d*d-.05*sin(d*3.14));o.w*=1.-smoothstep(.45,1.,d);fall=smoothstep(0.,.25,d);}
  else if(b){float d=clamp(u*1.7-h.x*.7,0.,1.),e=1.-d;o=B;o.x+=(h.y-.5)*uRes.x*.2*e*e;o.y-=uRes.y*1.2*e*e*e;o.w*=smoothstep(0.,.35,d);}
  else{o=A;o.w=0.;}
  float zu=u*u*(3.-2.*u),z=exp(mix(log(uZa),log(uZb),zu));
  o.xy=uC+(o.xy-uC)*z;o.z=min(o.z*z,mix(uAb.y,uBb.y,step(.5,u)));
  if(max(uAa.x>1.5?uAa.y:0.,uBa.x>1.5?uBa.y:0.)>30000.){float j=o.z*1.5*(1.-smoothstep(1.8,3.6,o.z));o.xy+=(h.yx-.5)*j;}
  vec2 m=o.xy-uMouse;float l=length(m);o.xy+=m/max(l,1.)*34.*pow(max(0.,1.-l/120.),2.)*step(o.z,30.);
  return o;
}
vec3 RICE=vec3(1.,.93,.78),TUR=vec3(1.,.478,.122),IND=vec3(.043,.055,.173),MAD=vec3(.42,.52,1.);
vec3 tone(float fall,float band){
  vec3 c=uKind<.5?mix(RICE,IND,uG):TUR;
  if(uBandOn>.5&&band>.5)c=uKind<.5?RICE:TUR;
  return mix(c,MAD,fall*.92);
}
float hole(vec2 p){vec2 d=abs(p-uHole.xy)-uHole.zw;return smoothstep(-6.,26.,length(max(d,0.))+min(max(d.x,d.y),0.));}
`;
const VP=COMMON+`void main(){float id=float(gl_VertexID);vec3 h=hh(id);float f;vec4 o=where_(id,h,uU,uT,f);
 float s=o.z*uDpr;float al=o.w;if(s<1.4){al*=max(.3,s/1.4);s=1.4;}
 al*=hole(o.xy);vS=s;vC=vec4(tone(f,0.),min(1.,al));
 if(al<.004||o.x<-40.||o.x>uRes.x+40.||o.y<-40.||o.y>uRes.y+40.){gl_Position=vec4(2.,2.,2.,1.);gl_PointSize=1.;return;}
 gl_Position=vec4(o.x/uRes.x*2.-1.,1.-o.y/uRes.y*2.,0.,1.);gl_PointSize=s;}`;
const FP=`#version 300 es
precision highp float;in vec4 vC;in float vS;out vec4 o;
void main(){float a=vC.a;if(vS>3.){float d=length(gl_PointCoord-.5)*vS;a*=1.-smoothstep(vS*.5-1.2,vS*.5,d);}if(a<.004)discard;o=vec4(vC.rgb*a,a);}`;
const VL=COMMON+`void main(){float id=float(gl_VertexID/2)*uSk;bool tail=(gl_VertexID&1)==1;vec3 h=hh(id);float f,g;
 vec4 o=where_(id,h,uU,uT,f),q=where_(id,h,uUp,uTp,g);float l=distance(o.xy,q.xy);
 float al=min(o.w,1.)*uLine*smoothstep(1.2,7.,l)*hole(o.xy);vS=1.;vC=vec4(tone(f,0.),tail?0.:al);
 if(al<.004){gl_Position=vec4(2.,2.,2.,1.);return;}
 vec2 p=tail?q.xy:o.xy;gl_Position=vec4(p.x/uRes.x*2.-1.,1.-p.y/uRes.y*2.,0.,1.);}`;
const FL=`#version 300 es
precision highp float;in vec4 vC;in float vS;out vec4 o;void main(){o=vec4(vC.rgb*vC.a,vC.a);}`;
function prog(v,f){const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const h=gl.createShader(t);gl.shaderSource(h,s);gl.compileShader(h);if(!gl.getShaderParameter(h,gl.COMPILE_STATUS))throw new Error(gl.getShaderInfoLog(h));gl.attachShader(p,h)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw new Error(gl.getProgramInfoLog(p));
  const u={};for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){const n=gl.getActiveUniform(p,i).name.replace('[0]','');u[n]=gl.getUniformLocation(p,n)}return{p,u}}
let P,L,buf={},STEP=1,SK=1,LV=0,ok=!!gl;
function shuffle(n){const a=new Float32Array(n);for(let i=0;i<n;i++)a[i]=i;let s=1234567;for(let i=n-1;i>0;i--){s=Math.imul(s,1664525)+1013904223|0;const j=((s>>>0)%(i+1));const t=a[i];a[i]=a[j];a[j]=t}return a}
function buffers(){
  SK=Math.max(1,Math.round(7/STEP));
  for(const[k,n0]of[['c',NC],['a',NA]]){const n=Math.ceil(n0/STEP),s=shuffle(n);
    if(buf[k]){for(const x of ['vp','vl'])gl.deleteVertexArray(buf[k][x]);buf[k].b.forEach(x=>gl.deleteBuffer(x))}const bs=[];
    const mk=d=>{const v=gl.createVertexArray();gl.bindVertexArray(v);const q=gl.createBuffer();bs.push(q);gl.bindBuffer(gl.ARRAY_BUFFER,q);gl.bufferData(gl.ARRAY_BUFFER,d,gl.STATIC_DRAW);gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,1,gl.FLOAT,false,0,0);return v};
    const nl=Math.max(Math.ceil(n/SK),Math.min(n,5000)),d=new Float32Array(nl*2);for(let i=0;i<nl;i++)d[2*i]=d[2*i+1]=s[Math.min(n-1,i*SK)];buf[k]={n,nl,b:bs,vp:mk(s),vl:mk(d)}}
  gl.bindVertexArray(null);
  $('#legend').textContent=(STEP===1?'One dot is one company.':`One dot here is about ${STEP} companies.`);
}
/* small sets always show one dot per item, whatever the density */
const stepFor=(a,b)=>{const m=Math.max(a.t===0||a.t===1?0:a.n,b.t===0||b.t===1?0:b.n);return m&&m<=5000&&a.t>1&&b.t>1?1:STEP};

function size(){
  W=innerWidth;H=innerHeight;mob=W<=820;D=Math.min(devicePixelRatio||1,2,Math.max(.75,Math.sqrt([6e6,4e6,2.4e6,1.5e6][LV]/(W*H))));
  cv.width=W*D|0;cv.height=H*D|0;
  beats=$$('.beat').map(e=>({id:e.id,e,h:+e.dataset.h*(mob?.85:1)}));
  let y=0;for(const b of beats){b.y=y;y+=b.h*H}total=y;
  $('#track').style.height=(y+H)+'px';
  scenes();place();
}
/* the dot that sits in the very middle, so the zoom starts on one company */
function centre(){const n=Math.ceil(NC/STEP),cols=Math.ceil(Math.sqrt(n*W/H)-.001);let cell=W/cols;const rows=Math.ceil(n/cols);if(rows*cell>H)cell=H/rows;
  const ox=(W-cols*cell)/2,oy=(H-rows*cell)/2;return[ox+(Math.floor(cols*(mob?.5:.8))+.5)*cell,oy+(Math.floor(rows*(mob?.3:.5))+.5)*cell]}

/* ---------- state from scroll ---------- */
let T=0,Ts=0,seg=0,u=0,uPrev=0,segPrev=0,t0=performance.now(),mouse=[-999,-999],tilt=[0,0],band=null,hole=[-999,-999,0,0];
const yToT=y=>{let i=beats.length-1;while(i>0&&y<beats[i].y)i--;const b=beats[i];return i+Math.min(1,(y-b.y)/(b.h*H))};
const TToY=t=>{const i=Math.min(beats.length-1,Math.floor(t));return beats[i].y+(t-i)*beats[i].h*H};
const smooth=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};

let FR=[0,0,1,1];const frameF=()=>mob?[W*.5,H*.36,W*.56,H*.62]:beatNow==='end'?[W*.75,H*.52,Math.min(W*.205,H*.46),H*.72]:[W*.695,H*.53,Math.min(W*.262,H*.56),H*.74];
function draw(kind,k0,k1,t,tp,du){
  const A=k0[kind],B=k1[kind],b=buf[kind];
  const vis=s=>s.t<2||(s.n>0&&s.a>0);if(!vis(A)&&!vis(B))return;
  const st=stepFor(A,B),big=Math.max(A.t<2?1e9:A.n,B.t<2?1e9:B.n);
  let n=Math.min(b.n,Math.ceil(big/st));
  if(A.t===1&&B.t===1)n=Math.min(n,Math.ceil(3400/st)+1);
  const set=(p,o)=>{gl.useProgram(p.p);const U=p.u,s=(k,...v)=>{if(U[k]!=null)gl['uniform'+v.length+'f'](U[k],...v)};
    s('uRes',W,H);s('uDpr',D);s('uT',t);s('uTp',tp);s('uU',u);s('uUp',Math.min(1,Math.max(0,u-du*2.4)));s('uKind',kind==='c'?0:1);s('uStep',st);
    s('uG',k0.g+(k1.g-k0.g)*smooth(.25,.75,u));s('uZa',A.z||1);s('uZb',B.z||1);s('uC',...C);
    s('uBandOn',band?1:0);s('uBandA',band?band[0]:0);s('uBandB',band?band[1]:0);s('uLine',o||0);
    s('uMouse',...mouse);s('uTilt',.40+tilt[1]*.25,0,0);s('uHole',...hole);
    const F=FR;
    s('uF',F[0]+tilt[0]*14,F[1],F[2],F[3]);
    for(const[q,S]of[['A',A],['B',B]]){const r=S.r||[0,0,1,1];s('u'+q+'a',S.t,S.t<2?1e9:S.n,S.a,0);s('u'+q+'b',S.k||.6,S.m||60,(S.n===NC||S.n===NA)?1:0,S.cols||0);s('u'+q+'r',...r)}
    if(U.uBin!=null)gl.uniform1fv(U.uBin,BIN)};
  if(Math.abs(du)>1e-5&&!REDUCED&&LV<3){const sk=n>5000?SK:1;set(L,big>2e5?.42:big>2e4?.5:.6);gl.uniform1f(L.u.uSk,sk);gl.bindVertexArray(b.vl);gl.drawArrays(gl.LINES,0,Math.min(b.nl,Math.ceil(n/sk))*2)}
  set(P);gl.bindVertexArray(b.vp);gl.drawArrays(gl.POINTS,0,n);
}
const BIN=new Float32Array(14);{let c=0;WHY.forEach((w,i)=>{BIN[i]=c;c+=w[1]});BIN[13]=c}
let C=[0,0],beatNow='start',last=performance.now(),slow=0,frames=0;
const num=$('#num'),unit=$('#unit'),cnt=$('#count');
/* the space behind everything: a small painted sky, a bent grid that falls into the funnel, and stars that stretch into streaks when you move */
const MOOD={start:[[5,7,26],[11,14,44],[58,40,120]],read:[[5,9,34],[10,18,60],[24,74,168]],want:[[5,9,34],[10,18,60],[24,74,168]],people:[[16,7,30],[30,14,52],[150,46,70]],miss:[[16,7,30],[30,14,52],[150,46,70]],cut:[[7,8,34],[14,18,62],[60,62,170]],apps:[[4,12,38],[8,24,62],[18,96,176]],indian:[[4,12,38],[8,24,62],[18,96,176]],bench:[[4,12,38],[8,24,62],[18,96,176]],users:[[4,14,36],[8,28,58],[14,110,160]],fit:[[4,14,36],[8,28,58],[14,110,160]],kept:[[5,9,34],[10,18,60],[24,74,168]],research:[[7,8,34],[14,18,62],[60,62,170]],reviews:[[16,7,30],[30,14,52],[150,46,70]],limits:[[16,7,30],[30,14,52],[150,46,70]],desk:[[4,12,38],[8,24,62],[18,96,176]]};
const TURM={d:[238,92,20],b:[255,122,31],l:[255,196,120]};
function mood(T){const i=Math.min(beats.length-1,Math.max(0,Math.floor(T+.15))),f=smooth(.55,.98,T-i),A=MOOD[beats[i].id]||MOOD.start,B=MOOD[(beats[i+1]||beats[i]).id]||MOOD.start,x=n=>A[n].map((v,k)=>v+(B[n][k]-v)*f);return{d:x(0),b:x(1),l:x(2)}}
const dye=$('#dye'),dg=dye.getContext('webgl2',{antialias:false,alpha:false});let SKY=null,dLast=-1,warp=0,warpDir=1,travel=0,tOld=0,ground='',turned=null,seen='',still=0;
const STARS=1100,RINGS=30,SPOKES=72,SEG=26;
if(dg){try{
  const pr=(v,f)=>{const p=dg.createProgram();for(const[t,x]of[[dg.VERTEX_SHADER,v],[dg.FRAGMENT_SHADER,f]]){const h=dg.createShader(t);dg.shaderSource(h,'#version 300 es\nprecision highp float;\n'+x);dg.compileShader(h);if(!dg.getShaderParameter(h,dg.COMPILE_STATUS))throw new Error(dg.getShaderInfoLog(h));dg.attachShader(p,h)}dg.linkProgram(p);if(!dg.getProgramParameter(p,dg.LINK_STATUS))throw new Error(dg.getProgramInfoLog(p));
    const u={};for(let i=0;i<dg.getProgramParameter(p,dg.ACTIVE_UNIFORMS);i++){const n=dg.getActiveUniform(p,i).name;u[n]=dg.getUniformLocation(p,n)}return{p,u}};
  const TRI='void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0.,1.);}';
  const HASH='float h1(float n){return fract(sin(n*12.9898)*43758.5453);}';
  SKY={
   paint:pr(TRI,`out vec4 o;uniform vec2 r,m,c;uniform float t,s,k;uniform vec3 d,b,l,w;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float f(vec2 p){float a=.5,v=0.;for(int i=0;i<4;i++){v+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.1;a*=.5;}return v;}
void main(){vec2 u=gl_FragCoord.xy/r,A=vec2(r.x/r.y,1.),p=(u-.5)*A*1.5;p.y+=s*.3;
 vec2 q=vec2(f(p+vec2(0.,t*.05)),f(p+vec2(5.2,1.3)-t*.04));float a=f(p+2.4*q+vec2(t*.03,0.));
 vec3 x=mix(d,b,smoothstep(.15,.55,a));x=mix(x,l,smoothstep(.5,.86,a)*.62*k);
 float g=length((u-c)*A);x+=w*(exp(-g*g*7.)*.20+exp(-g*3.2)*.10)*k;
 float mm=length((u-m)*A);x+=l*exp(-mm*mm*16.)*.16*k;o=vec4(x,1.);}`),
   blit:pr(TRI,`out vec4 o;uniform sampler2D i;uniform vec2 r;float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
void main(){vec3 x=texture(i,gl_FragCoord.xy/r).rgb;x+=(h(gl_FragCoord.xy*.731)-.5)*.022;o=vec4(x,1.);}`),
   grid:pr(`uniform vec4 F;uniform vec2 r;uniform vec3 T;uniform float t,al;uniform int ring;out float a;
void main(){float N=${SEG}.;int L=gl_VertexID/2;float A,q;
 if(ring==1){int k=L/${SPOKES};q=fract((float(k)+t)/${RINGS}.);A=float(L%${SPOKES}+(gl_VertexID&1))*6.28319/${SPOKES}.;}
 else{int k=L/${SEG};A=float(k)*6.28319/${SPOKES}.;q=float(L%${SEG}+(gl_VertexID&1))/N;}
 float R=F.z*(1.+pow(1.-q,1.7)*4.2),y=-.5*F.w-F.w*.30*(1.-F.z/R);
 vec3 p=vec3(cos(A)*R,y,sin(A)*R);float c=cos(T.x),s=sin(T.x);p.yz=mat2(c,s,-s,c)*p.yz;
 float P=4.*F.z,z=P+p.z;a=al*smoothstep(0.,.22,q)*(1.-smoothstep(.86,1.,q)*.6)*smoothstep(P*.12,P*.5,z);
 vec2 x=F.xy+p.xy*P/max(z,P*.1);gl_Position=z<P*.12?vec4(2.,2.,2.,1.):vec4(x.x/r.x*2.-1.,1.-x.y/r.y*2.,0.,1.);}`,`in float a;out vec4 o;uniform vec3 col;void main(){o=vec4(col*a,a);}`),
   star:pr(`uniform vec2 r,c;uniform float t,w,px,al,dir;out vec4 v;out float e;${HASH}
void main(){float i=float(gl_InstanceID);vec2 q=vec2(gl_VertexID&1,gl_VertexID>>1);
 float an=h1(i+1.)*6.28319,ra=.06+1.25*sqrt(h1(i*3.7+2.)),sp=.35+h1(i*1.9+5.)*.65,z=fract(h1(i*7.3)-t*sp);
 float d=.10+z*1.25,len=.004+w*sp*.62;float z2=min(d+len,1.6);
 vec2 A=vec2(cos(an),sin(an))*ra,p1=A/d,p2=A/z2;float S=r.y*.42;p1=c+p1*S;p2=c+p2*S;
 vec2 dd=p1-p2;float L=max(length(dd),1e-3);vec2 n=vec2(-dd.y,dd.x)/L,f=dd/L;
 float wd=(.55+1.5*h1(i*5.1))*px*mix(1.35,.5,clamp(d,0.,1.));float mn=max(0.,wd*2.-L)*.5;
 vec2 p=mix(p2-f*mn,p1+f*mn,q.x)+n*(q.y-.5)*2.*wd;
 gl_Position=vec4(p.x/r.x*2.-1.,1.-p.y/r.y*2.,0.,1.);
 float k=h1(i*2.3+9.);vec3 C=k<.42?vec3(1.,.93,.78):k<.70?vec3(1.,.50,.16):k<.86?vec3(1.,.66,.52):vec3(.62,.78,1.);
 float a=al*smoothstep(1.35,.75,d)*smoothstep(.10,.2,d)*(.35+.65*h1(i*11.));v=vec4(C,a);e=q.x;}`,`in vec4 v;in float e;out vec4 o;uniform vec3 ov;uniform float om;void main(){float a=v.a*mix(1.,e,.75);o=vec4(mix(v.rgb,ov,om)*a,a);}`)};
  SKY.tex=dg.createTexture();dg.bindTexture(dg.TEXTURE_2D,SKY.tex);dg.texImage2D(dg.TEXTURE_2D,0,dg.RGBA,320,180,0,dg.RGBA,dg.UNSIGNED_BYTE,null);for(const[k,v]of[[dg.TEXTURE_MIN_FILTER,dg.LINEAR],[dg.TEXTURE_MAG_FILTER,dg.LINEAR],[dg.TEXTURE_WRAP_S,dg.CLAMP_TO_EDGE],[dg.TEXTURE_WRAP_T,dg.CLAMP_TO_EDGE]])dg.texParameteri(dg.TEXTURE_2D,k,v);
  SKY.fb=dg.createFramebuffer();dg.bindFramebuffer(dg.FRAMEBUFFER,SKY.fb);dg.framebufferTexture2D(dg.FRAMEBUFFER,dg.COLOR_ATTACHMENT0,dg.TEXTURE_2D,SKY.tex,0);dg.bindVertexArray(dg.createVertexArray())}catch(e){console.error(e);SKY=null}}
function dyeSize(){const s=Math.min(devicePixelRatio||1,Math.sqrt([2.4e6,1.5e6,.9e6,.5e6][LV]/(W*H)));dye.width=W*s|0;dye.height=H*s|0}
function space(t,mo,g,F,moving){
  if(!SKY)return;const dt=Math.min(.05,Math.max(0,t-tOld));tOld=t;const v=(T-Ts);
  warp+=((REDUCED?0:Math.min(1,Math.abs(v)*2.1))-warp)*(1-Math.exp(-dt*7));travel+=REDUCED?0:dt*(.018+warp*.55)*(v<-.002?-1:1);
  if(LV>1&&!moving&&t-dLast<(LV>2?.05:.032))return;dLast=t;
  const L=(a,b)=>a.map((x,i)=>(x+(b[i]-x)*g)/255),w=dye.width,h=dye.height,cx=F[0]/W,cy=1-(F[1]-F[3]*.36)/H,U=(p,n,...x)=>{if(p.u[n]!=null)dg['uniform'+x.length+'f'](p.u[n],...x)};
  if(LV<2||still%2===0||moving){dg.bindFramebuffer(dg.FRAMEBUFFER,SKY.fb);dg.viewport(0,0,320,180);dg.disable(dg.BLEND);const p=SKY.paint;dg.useProgram(p.p);U(p,'r',320,180);U(p,'m',mouse[0]<0?-9:mouse[0]/W,1-mouse[1]/H);U(p,'c',cx,cy);U(p,'t',REDUCED?0:t);U(p,'s',Ts);U(p,'k',1);U(p,'d',...L(mo.d,TURM.d));U(p,'b',...L(mo.b,TURM.b));U(p,'l',...L(mo.l,TURM.l));U(p,'w',...[.9,.36,.10].map((x,i)=>x*(1-g)+g*[.0,.06,.05][i]));dg.drawArrays(dg.TRIANGLES,0,3)}
  dg.bindFramebuffer(dg.FRAMEBUFFER,null);dg.viewport(0,0,w,h);{const p=SKY.blit;dg.useProgram(p.p);U(p,'r',w,h);dg.drawArrays(dg.TRIANGLES,0,3)}
  dg.enable(dg.BLEND);dg.blendFunc(dg.ONE,dg.ONE_MINUS_SRC_ALPHA);
  const well=beatNow==='start'||beatNow==='end'?1:0;wellA+=((well?.34:.13)-wellA)*(1-Math.exp(-dt*3));
  {const p=SKY.grid;dg.useProgram(p.p);U(p,'F',...F);U(p,'r',W,H);U(p,'T',.40+tilt[1]*.25,0,0);U(p,'col',...(g>.5?[.24,.05,.02]:[.62,.70,1.]));U(p,'al',wellA*(g>.5?1.3:1));
   dg.uniform1i(p.u.ring,1);U(p,'t',(travel*7+(REDUCED?0:t*.12))%RINGS);dg.drawArrays(dg.LINES,0,RINGS*SPOKES*2);dg.uniform1i(p.u.ring,0);dg.drawArrays(dg.LINES,0,SPOKES*SEG*2)}
  if(g<.5)dg.blendFunc(dg.ONE,dg.ONE);{const p=SKY.star;dg.useProgram(p.p);U(p,'r',W,H);U(p,'c',F[0],F[1]-F[3]*.36);U(p,'t',travel);U(p,'w',warp);U(p,'px',Math.max(.8,Math.min(W,H*1.78)/1440));U(p,'al',(g<.5?.75:.5)*(1+warp*.5));U(p,'ov',1,.95,.85);U(p,'om',g>.5?1:0);dg.drawArraysInstanced(dg.TRIANGLE_STRIP,0,4,[STARS,800,450,220][LV])}}
let wellA=.34;
/* four quality levels. The first is one dot per company; slower machines draw fewer dots and fewer pixels */
const LVS=[1,2,5,12];let win=[],calm=0;
function level(n){n=Math.max(0,Math.min(3,n));if(n===LV&&buf.c)return;LV=n;if(!Q.has('step'))STEP=LVS[n];D=Math.min(devicePixelRatio||1,2,Math.max(.75,Math.sqrt([6e6,4e6,2.4e6,1.5e6][LV]/(W*H))));cv.width=W*D|0;cv.height=H*D|0;dyeSize();if(ok)buffers();win=[];still=0;document.body.dataset.q=n}
function watch(ms,moving){if(Q.has('q')||Q.has('step')||document.visibilityState!=='visible'||performance.now()-t0<900||ms>400)return;win.push(ms);if(win.length>50)win.shift();
  if(win.length===50&&LV<3){const s=[...win].sort((a,b)=>a-b),slow=win.filter(x=>x>25).length;if(slow>17||s[25]>21){calm++;win=[];if(calm>=1){calm=0;level(LV+1)}}}}
/* time the heaviest moment before anyone sees it */
let again=0;
function trial(up){if(!ok||Q.has('step')||Q.has('q'))return;const px=new Uint8Array(4),A=KF.find(k=>k.b==='flip'&&k.c.n===NC&&k.c.z===1),B=KF.find(k=>k.b==='cut');if(!A||!B)return;
  FR=frameF();const run=()=>{const a=performance.now();u=.45;C=centre();gl.viewport(0,0,cv.width,cv.height);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);draw('c',A,B,1,.96,.03);gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);return performance.now()-a};
  const time=()=>{for(let i=0;i<3;i++)run();return Math.min(run(),run(),run(),run())};
  if(up){const was=LV;level(LV-1);const ms=time();TRY.push([LV,+ms.toFixed(1),'up']);if(ms>8)level(was)}
  else for(let i=0;i<3;i++){const ms=time();TRY.push([LV,+ms.toFixed(1)]);if(ms<9||LV>=2)break;level(LV+1)}
  u=0;gl.clear(gl.COLOR_BUFFER_BIT)}
const TRY=[];
function frame(now){
  if(again&&now>again&&now>keyed&&Math.abs(T-Ts)<1e-4&&(beatNow==='read'||beatNow==='want')){again=0;if(LV===2&&innerWidth>820)trial(1);last=now=performance.now()}
  const dt=Math.min(.05,(now-last)/1000);const raw=now-last;last=now;
  Ts+=(T-Ts)*(REDUCED?1:1-Math.exp(-dt*(now<keyed?34:15)));if(Math.abs(T-Ts)<1e-5)Ts=T;
  let j=0;while(j<KF.length-2&&KF[j+1].T<=Ts)j++;
  const k0=KF[j],k1=KF[j+1];u=Math.min(1,Math.max(0,(Ts-k0.T)/Math.max(1e-6,k1.T-k0.T)));
  let du=j===segPrev?u-uPrev:0;if(k0.c===k1.c&&k0.a===k1.a)du=0;segPrev=j;uPrev=u;
  const t=(now-t0)/1000;C=centre();
  const g=k0.g+(k1.g-k0.g)*smooth(.25,.75,u);
  const mo=mood(Ts),col=mo.b.map((v,i)=>Math.round(v+(TURM.b[i]-v)*g));
  const fr=frameF();FR=FR[2]===1||Math.abs(FR[3]-fr[3])>H*.3?fr:FR.map((x,i)=>x+(fr[i]-x)*(1-Math.exp(-dt*6)));space(t,mo,g,[FR[0]+tilt[0]*14,FR[1],FR[2],FR[3]],Math.abs(T-Ts)>1e-4);
  const live=k0.c.t<2||k1.c.t<2||(k0.a.t<2&&k0.a.n>0)||(k1.a.t<2&&k1.a.n>0),key=[Ts.toFixed(5),mouse[0]|0,mouse[1]|0,W,H,D,STEP,band?band[0]:-1].join();
  if(ok&&(live||key!==seen||still<3)){still=key===seen?still+1:0;seen=key;gl.viewport(0,0,cv.width,cv.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);
    draw('c',k0,k1,t,t-.035,du);draw('a',k0,k1,t,t-.035,du)}
  const gs=`rgb(${col})`;if(gs!==ground){ground=gs;document.body.style.setProperty('--ground',gs)}const tn=g>.5;if(tn!==turned){turned=tn;document.body.style.setProperty('--ink',tn?'#0b0e2c':'#f4efe6');document.body.classList.toggle('turned',tn)}
  text(k0,k1);
  watch(raw,Math.abs(T-Ts)>1e-4);
  requestAnimationFrame(frame);
}
let railAt=-1;
function text(k0,k1){
  /* number */
  const has=k0.n>0||k1.n>0,oneGone=k0.b==='one'?1-smooth(.4,.55,Ts-k0.i):1,both=k0.n>0&&k1.n>0&&!k1.j,e=smooth(.05,.95,u);
  let n=both?Math.exp(Math.log(k0.n)+(Math.log(k1.n)-Math.log(k0.n))*e):(k0.n||k1.n);
  const op=(k0.b==='flip'||k1.b==='flip')&&n<60?Math.max(0,(n-6)/54):both?1:k1.j?(u<.5?1-smooth(0,.35,u):smooth(.6,1,u)):k0.n?1-smooth(0,.35,u):k1.n?smooth(.6,1,u):0;
  if(has){n=both&&e<1&&e>0?Math.round(n):Math.round(u<.5?(k0.n||k1.n):(k1.n||k0.n));num.textContent=n.toLocaleString('en-US');
    num.style.fontStretch=(50+88*Math.min(1,Math.log10(Math.max(1,n))/5.88)).toFixed(1)+'%';
    const w=k0.u==='company'&&n>1?k1.u:u<.5?(k0.u||k1.u):(k1.u||k0.u);if(unit.textContent!==w)unit.textContent=w}
  cnt.style.opacity=op*oneGone;const sc=mob?1:k0.s+(k1.s-k0.s)*smooth(.42,.98,u);cnt.style.transform=sc===1?'':`translateY(${((sc-1)*H*.235).toFixed(1)}px) scale(${sc.toFixed(3)})`;
  /* beats */
  const i=Math.min(beats.length-1,Math.floor(Ts+.12)),q=Ts-i;
  beatNow=beats[i].id;
  beats.forEach((b,m)=>{const d=Ts-m;const l=m===beats.length-1;
    const o=smooth(-.13,-.015,d)*(l?1:1-smooth(leave[b.id]||.6,(leave[b.id]||.6)+.17,d));
    const v=o>.01;if(v||b.v){b.e.style.opacity=o;b.e.style.visibility=v?'visible':'hidden';
      const y=d<0?(1-smooth(-.13,-.015,d))*34:-(smooth(leave[b.id]||.6,(leave[b.id]||.6)+.17,d))*34;
      b.e.style.transform=REDUCED||Math.abs(y)<.05?'':`translateY(${y.toFixed(1)}px)`;
      if(!b.hd)b.hd=$('h1,h2',b.e);const bl=REDUCED||LV>1||o>.985||!v?'':`blur(${((1-o)*9).toFixed(1)}px)`;if(bl!==b.bl){b.bl=bl;b.hd.style.filter=bl}
      const live=o>.5;if(live!==b.live){b.e.inert=!live;b.live=live;if(live)enter(b.id)}}b.v=v});
  if(i!==railAt){railAt=i;$$('#rail button').forEach((x,m)=>x.classList.toggle('on',m===i));sheetFor(beatNow)}
  
  /* the last dot grows until it is the page */
  const oi=beats.findIndex(b=>b.id==='one'),oq=Ts-oi,sun=$('#sun');
  if(oq>.42&&oq<.975){const d=(mob?110:210),o=R.one,x=o[0]+o[2]/2,y=o[1]+o[3]/2,big=2*Math.hypot(Math.max(x,W-x),Math.max(y,H-y))/d+.1,k=smooth(.44,.93,oq);
    sun.style.visibility='visible';sun.style.opacity=1-smooth(.935,.974,oq);sun.style.transform=`translate(${x-d/2}px,${y-d/2}px) scale(${Math.exp(Math.log(big)*k)})`;sun.style.width=sun.style.height=d+'px'}
  else sun.style.visibility='hidden';
  /* on the full-screen step the dots leave room for the number */
  const fi=beats.findIndex(b=>b.id==='flip'),fq=Ts-fi;
  if(fq>-.15&&fq<1.1){const c=cnt.getBoundingClientRect(),h=span($('#flip h2')),p=$('#flip p').getBoundingClientRect(),m=smooth(.24,.44,fq),L=(a,b)=>a+(b-a)*m;
    const x1=L(h.right+40,num.getBoundingClientRect().right+34),y0=L(c.top-40,c.top-34),y1=L(p.bottom+34,c.bottom+26),z=1-smooth(.74,.96,fq);
    hole=z>0?[(x1-60)/2-30,(y0+y1)/2,((x1+60)/2+30)*1,(y1-y0)/2*z]:[-999,-999,0,0]}
  else hole=[-999,-999,0,0];
}
const span=e=>{const r=document.createRange();r.selectNodeContents(e);return r.getBoundingClientRect()};
const leave={start:.34,read:.62,want:.62,people:.84,miss:.55,flip:.2,cut:.5,apps:.5,indian:.5,bench:.6,users:.5,fit:.62,kept:.55,research:.5,reviews:.5,one:.4,test:.6,limits:.6,desk:.62};

/* ---------- things you can touch ---------- */
function dots(host,items,cols,on,info){
  const g=document.createElement('div');g.className='dots';g.style.gridTemplateColumns=`repeat(${cols},auto)`;
  const tip=info&&Object.assign(document.createElement('p'),{className:'tip',textContent:info.start});
  items.forEach((it,i)=>{const b=document.createElement(info?'button':'button');b.type='button';b.innerHTML='<i></i><span></span>';b.lastChild.textContent=it[0];b.classList.toggle('on',!!on(it));
    if(info){const s=()=>tip.textContent=info.text(it);b.onmouseenter=s;b.onfocus=s;b.onclick=s}else b.tabIndex=-1;g.append(b)});
  host.append(g);if(tip)host.append(tip);return g}
/* the 25 deals, re-sorted by five questions */
const chips={},dealBox=$('#deals'),tip=Object.assign(document.createElement('p'),{className:'tip'}),TIP=(matchMedia('(hover:none)').matches?'Tap':'Point at')+' a company to see who started it.';
const flow=document.createElement('div');flow.className='flow';dealBox.append(flow,tip);tip.textContent=TIP;let cutAt=-1;
DEALS.forEach(d=>{const b=document.createElement('button');b.type='button';b.innerHTML='<i></i><span></span>';b.lastChild.textContent=d[0];const f=()=>tip.textContent=`${d[0]}, ${d[1]}. ${d[3]}.`.replace('..','.');b.onmouseenter=()=>{cycle(0);f()};b.onfocus=f;b.onclick=f;chips[d[0]]=b});
const asks=$('#asks');CUTS.forEach((c,i)=>{const b=document.createElement('button');b.type='button';b.innerHTML='<b></b><span></span>';b.firstChild.textContent=c.q;b.lastChild.textContent=c.a;b.onclick=()=>{cycle(0);sortDeals(i)};b.onmouseenter=()=>{cycle(0);if(cutAt!==i)sortDeals(i)};asks.append(b)});
/* the deals re-sort themselves once, one question at a time, unless someone takes over */
let cyc=null;function cycle(on){clearTimeout(cyc);cyc=null;if(!on||REDUCED)return;let i=0;const f=()=>{if(beatNow!=='read')return;i++;sortDeals(i%5);if(i<5)cyc=setTimeout(f,2100)};cyc=setTimeout(f,2300)}
function sortDeals(f){cutAt=f;$$('button',asks).forEach((b,i)=>b.setAttribute('aria-expanded',i===f));
  const old={};for(const n in chips)old[n]=chips[n].isConnected?chips[n].getBoundingClientRect():null;
  flow.textContent='';CUTS[f].g.forEach(([t,l],gi)=>{const s=document.createElement('section'),h=document.createElement('h3'),w=document.createElement('div');h.innerHTML='<b></b><span></span>';h.firstChild.textContent=l.length;h.lastChild.textContent=t;l.forEach(n=>{chips[n].classList.toggle('on',gi===0);w.append(chips[n])});s.append(h,w);flow.append(s)});
  if(REDUCED)return;let k=0;for(const n in chips){const o=old[n],e=chips[n];if(!o||!o.width)continue;const c=e.getBoundingClientRect(),dx=o.left-c.left,dy=o.top-c.top;if(Math.abs(dx)+Math.abs(dy)<1)continue;
    gsap.fromTo(e,{x:dx,y:dy},{x:0,y:0,duration:.75,ease:'power3.inOut',delay:(k++)*.008,overwrite:true,clearProps:'transform'})}
  gsap.fromTo($$('h3',flow),{opacity:0},{opacity:1,duration:.4,delay:.3})}
/* the twelve questions */
ASK.forEach(([q,k,mine])=>{const li=document.createElement('li');li.innerHTML='<span></span><a target="_blank" rel="noopener"></a>';li.firstChild.textContent=q;const a=li.lastChild;a.href=SRC[k][1];a.textContent=SRC[k][0]+(mine?' (my reading)':'');$('#tests').append(li)});
DAY.forEach(([w,x,st,on])=>{const li=document.createElement('li');li.innerHTML='<b></b><span></span><em></em>';li.children[0].textContent=w;li.children[1].textContent=x;li.children[2].textContent=st;if(on)li.className='live';$('#day').append(li)});
/* the working behind each step */
const sheet=$('#sheet'),sBody=$('#sheet .in'),wb=$('#workings');let sheetId='',open=false;
function sheetFor(id){if(open)shut();sheetId=WORK[id]?id:'';wb.classList.toggle('none',!sheetId)}
function show(){if(!sheetId)return;const[t,parts,links]=WORK[sheetId];sBody.textContent='';const el=(n,c,x)=>{const e=document.createElement(n);if(c)e.className=c;if(x!=null)e.textContent=x;return e};
  sBody.append(el('h2','',t));
  parts.forEach(p=>{if(p.h)sBody.append(el('h3','',p.h));if(p.p)sBody.append(el('p','',p.p));
    if(p.t){const T=el('table'),big=p.t[0].length===2&&/^[\d,]+$|^\d+ (of|weeks)/.test(p.t[0][0]);if(big)T.className='big';p.t.forEach(row=>{const tr=el('tr');row.forEach((c,i)=>{if(i===2&&SRC[c]){const td=el('td','src'),a=el('a','',SRC[c][0]);a.href=SRC[c][1];a.target='_blank';a.rel='noopener';td.append(a);tr.append(td)}else tr.append(el('td','',c))});T.append(tr)});sBody.append(T)}
    if(p.f)sBody.append(el('p','note',p.f))});
  if(links.length){const p=el('p','files');links.forEach(([x,u])=>{const a=el('a','',x);a.href=GH+u;a.target='_blank';a.rel='noopener';p.append(a)});sBody.append(p)}
  sBody.scrollTop=0;open=true;sheet.inert=false;sheet.classList.add('open');document.body.classList.add('reading');wb.setAttribute('aria-expanded',true);if(lenis)lenis.stop();stop();$('#shut').focus({preventScroll:true})}
function shut(){if(!open)return;open=false;sheet.classList.remove('open');sheet.inert=true;document.body.classList.remove('reading');wb.setAttribute('aria-expanded',false);if(lenis)lenis.start();if(sheet.contains(document.activeElement))wb.focus({preventScroll:true})}
wb.onclick=()=>open?shut():show();$('#shut').onclick=shut;$('#veil').onclick=shut;
dots($('#nine'),LS,3,d=>d[1]);
const back=$('#back'),bg=[];
/* found eight months before the deal was announced */
const EARLY={people:['Oolka','Plazza','Cent'],both:['Oolka','Snabbit','Trackk','SuperLiving','LehLah','Plazza','NeoSapien','Cent']};
for(const[t,l,c]of[['Nine of your recent deals',LS,3],['25 startups from funding round-ups',FAIR,5]]){const s=document.createElement('section');s.innerHTML='<h3></h3>';s.firstChild.textContent=t;back.append(s);bg.push([dots(s,l,c,d=>0),l])}
let how='both',strict=1;
function mode(){$$('#how button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.m===how));$$('#lead button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.s===strict));
  const hit=x=>strict?EARLY[how].includes(x[0]):!!x[how==='people'?1:2];
  bg.forEach(([g,l])=>[...g.children].forEach((b,i)=>setTimeout(()=>b.classList.toggle('on',hit(l[i])),REDUCED?0:i*14)));
  $('#score').textContent=`${LS.filter(hit).length} of your 9 deals and ${FAIR.filter(hit).length} of the 25 others.`}
$$('#how button').forEach(b=>b.onclick=()=>{how=b.dataset.m;mode()});$$('#lead button').forEach(b=>b.onclick=()=>{strict=+b.dataset.s;mode()});mode();
/* what each deal looked like eight months before */
BENCH.forEach(([n,st,x,lv,v])=>{const li=document.createElement('li');li.className='l'+lv;li.innerHTML='<b></b><u></u><span></span>';li.children[0].textContent=n;li.children[2].textContent=x;if(v)li.children[1].innerHTML=`<i class="f" style="width:${(Math.log10(v)-2)*25}%"></i>`;$('#before ol').append(li)});
/* names next to the dots */
function named(host,l,last){const h=$(host);l.concat(last?[last]:[]).forEach((n,i)=>{const e=document.createElement('span');e.textContent=n;if(n===last)e.className='pick';h.append(e)})}
named('#n92',N92,'In my memo');{const e=document.createElement('span');e.textContent='and 1 more';$('#n92').append(e)}named('#n13',N13,'The one in my memo');
const bins=$('#bins');if(matchMedia('(hover:none)').matches)$('#why').textContent='Tap a row to see what it means.';WHY.forEach((w,i)=>{const b=document.createElement('button');b.type='button';b.innerHTML='<span></span><b></b>';b.firstChild.textContent=i?w[0]:'Kept';b.lastChild.textContent=w[1];
  const s=()=>{$('#why').textContent=`${i?w[0]:'Kept'}, ${w[1]}. ${w[2].replace(/^Kept\. /,'')}`;$$('button',bins).forEach(x=>x.classList.toggle('sel',x===b))};b.onmouseenter=s;b.onfocus=s;b.onclick=s;bins.append(b)});
function place(){
  const b=R.bins;$$('button',bins).forEach((e,i)=>Object.assign(e.style,{left:R.reg[0]+'px',width:(b.x-R.reg[0])+'px',top:(b.y+i*b.row)+'px',height:b.row+'px'}));
  const d=$('#deals');d.style.left=R.reg[0]+'px';d.style.right=mob?'':(W-R.reg[0]-R.reg[2])+'px';d.style.top=(H*(mob?.11:.13))+'px';const te=$('#tests');te.style.left=R.reg[0]+'px';te.style.right=mob?'':(W-R.reg[0]-R.reg[2])+'px';for(const k of ['#day']){const e=$(k);e.style.left=R.reg[0]+'px';e.style.right=mob?'':(W-R.reg[0]-R.reg[2])+'px'}const be=$('#before');be.style.left=R.reg[0]+'px';be.style.right=mob?'':(W-R.reg[0]-R.reg[2])+'px';const n=$('#nine');n.style.left=(R.reg[0]+R.reg[2]*.12)+'px';n.style.top=(H*.27)+'px';
  for(const[k,S,g]of[['#n92',R.reg,10],['#n13',R.row,18]]){const e=$(k);if(mob)continue;const c=k==='#n92'?5:2,N=k==='#n92'?92:13,rw=Math.ceil(N/c),m=k==='#n92'?Math.max(8,H*.013):H*.05;Object.assign(e.style,{left:S[0]+'px',top:S[1]+'px',width:S[2]+'px',height:S[3]+'px'});[...e.children].forEach((x,i)=>Object.assign(x.style,{left:(i%c)*S[2]/c+m+g*.8+'px',top:(Math.floor(i/c)+.5)*S[3]/rw+'px'}))}
  const s=$$('#doors span');if(s[0]){const r=R.door;Object.assign($('#doors').style,{left:r[0]+'px',top:(r[1]-64)+'px'});s[0].style.top='0px';s[1].style.top='26px'}
}
const VB=[[0,.12],[.12,.24],[.24,.38],[.38,.52],[.52,.66],[.66,.78],[.78,.87],[.87,.94],[.94,1.01]];
STEPS.forEach((s,i)=>{const li=document.createElement('li'),b=document.createElement('button');b.type='button';b.innerHTML='<b></b><span></span>';b.firstChild.textContent=s[0].toLocaleString('en-US');b.firstChild.style.fontStretch=(56+80*Math.log10(Math.max(1.5,s[0]))/5.88)+'%';b.lastChild.textContent=s[1];
  b.onmouseenter=b.onfocus=()=>band=VB[i];b.onmouseleave=b.onblur=()=>band=null;b.onclick=()=>go(beats.findIndex(x=>x.id===s[2]));li.append(b);$('#steps').append(li)});
function enter(id){
  if(REDUCED)return;
  if(id==='read'){sortDeals(0);cycle(1)}
  if(id==='research'||id==='reviews')gsap.fromTo('#'+(id==='research'?'n92':'n13')+' span',{opacity:0},{opacity:1,duration:.4,delay:.55,stagger:id==='research'?.006:.05});
  if(id==='want')gsap.fromTo('#tests li',{x:26,opacity:0},{x:0,opacity:1,duration:.55,ease:'power3.out',stagger:.035,clearProps:'transform'});
  if(id==='bench')gsap.fromTo('#before i.f',{scaleX:0},{scaleX:1,duration:.9,ease:'power3.out',stagger:.04});gsap.fromTo('#before li',{x:26,opacity:0},{x:0,opacity:1,duration:.5,ease:'power3.out',stagger:.04,clearProps:'transform,opacity'});
  if(id==='desk')gsap.fromTo('#day li',{x:26,opacity:0},{x:0,opacity:1,duration:.5,ease:'power3.out',stagger:.05,clearProps:'transform,opacity'});
  if(id==='end')gsap.fromTo('#steps li',{x:-18,opacity:0},{x:0,opacity:1,duration:.5,ease:'power3.out',stagger:.04});
}
/* the menu is a small funnel: each bar is as wide as the step's number */
function rail(){const r=$('#rail');r.textContent='';beats.forEach((b,i)=>{const n=Math.max(0,...KF.filter(k=>k.b===b.id&&k.q<.3).map(k=>k.n));const e=document.createElement('button');e.type='button';e.setAttribute('aria-label',$('h1,h2',b.e).textContent);e.title=$('h1,h2',b.e).textContent;const w=b.id==='flip'?46:n?6+40*Math.log10(n)/5.9:4;e.innerHTML=`<i style="width:${w}px"></i>`;e.onclick=()=>go(i);r.append(e)})}

/* ---------- getting around ---------- */
let lenis=null,auto=null;
const lenisOn=()=>{if(REDUCED||typeof Lenis==='undefined')return;lenis=new Lenis({lerp:.11,wheelMultiplier:.9});lenis.on('scroll',()=>T=yToT(scrollY));const f=t=>{lenis.raf(t);requestAnimationFrame(f)};requestAnimationFrame(f)};
const REST={people:.1,flip:0,start:0};
function go(i,dur){i=Math.max(0,Math.min(beats.length-1,i));const y=TToY(i+(REST[beats[i].id]??.06));const far=Math.abs(i-Ts);dur=dur||Math.min(3.4,1.5+far*.32);
  if(lenis)lenis.scrollTo(y+1,{duration:dur,easing:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2,force:true});else scrollTo({top:y+1})}
/* arrow keys stop at every change, including the ones inside a step */
const STOPS=()=>{const s=[];beats.forEach((b,i)=>{if(b.id==='people')s.push(i+.82);else if(b.id==='flip')s.push(i+.05,i+.7);else s.push(i+(REST[b.id]??.06))});return s};
/* where the picture next changes after t: a key press starts from there, so something moves on the very next frame */
function dead(t,within){const i=Math.min(beats.length-1,Math.floor(t+1e-6)),q=t-i,id=beats[i].id;let e=i+1;
  let j=0;while(j<KF.length-2&&KF[j+1].T<=t+1e-6)j++;while(j<KF.length-1&&KF[j].c===KF[j+1].c&&KF[j].a===KF[j+1].a&&KF[j].g===KF[j+1].g)j++;e=Math.min(e,Math.max(t,KF[j].T));
  if(!within)e=Math.min(e,i+Math.max(q,leave[id]||.6));
  return e}
const quick=x=>1-Math.pow(1-x,2.7);let keyed=0;
function hop(d){const s=STOPS();let i;if(d>0)i=s.findIndex(x=>x>aim+.03);else{i=s.length-1;while(i>0&&s[i]>=aim-.03)i--}if(i<0)return;const from=aim;aim=s[i];keyed=performance.now()+2600;warp=Math.max(warp,REDUCED?0:.8);
  let to=aim;const near=Math.abs(T-from)<.6;
  if(d>0){const e=Math.min(dead(Math.max(T,from),Math.floor(from)===Math.floor(aim)),aim-.02);if(near&&e>T){T=Ts=e;const y=TToY(e)+1;if(lenis)lenis.scrollTo(y,{immediate:true,force:true});else scrollTo({top:y})}}
  else to=Math.max(aim,dead(aim,Math.floor(from)===Math.floor(aim))-.02);
  const y=TToY(to)+1,id=beats[Math.floor(aim)].id,big=id==='flip'&&aim%1>.5,run=id==='people'&&d>0;if(lenis)lenis.scrollTo(y,{duration:run?4.6:big?2.3:Math.floor(from)===Math.floor(aim)?.7:1.15,easing:run?(x=>1-Math.pow(1-x,1.3)):quick,force:true});else scrollTo({top:y})}
let aim=0,used=0,wheeled=0;
function move(t,d){const y=TToY(t)+1;if(lenis)lenis.scrollTo(y,{duration:d,easing:x=>x<.5?2*x*x:1-Math.pow(-2*x+2,2)/2,force:true});else scrollTo({top:y})}
function press(d){used++;document.body.classList.add('knows');document.body.classList.remove('nudge');shut();stop();hop(d)}
addEventListener('scroll',()=>{T=yToT(scrollY)},{passive:true});
addEventListener('wheel',e=>{if(open)return;stop();setTimeout(()=>aim=T,350);if(!used&&(wheeled+=Math.abs(e.deltaY))>H*2.2){document.body.classList.add('nudge');setTimeout(()=>document.body.classList.remove('nudge'),6000);wheeled=-1e9}},{passive:true});addEventListener('touchmove',()=>{stop();aim=T},{passive:true});
addEventListener('keydown',e=>{if(e.metaKey||e.ctrlKey||e.altKey)return;const k=e.key,btn=e.target.closest&&e.target.closest('button,a');
  if(k==='ArrowDown'||k==='ArrowRight'||k==='PageDown'||(k===' '&&!btn&&!open)){e.preventDefault();press(1)}
  else if(k==='ArrowUp'||k==='ArrowLeft'||k==='PageUp'){e.preventDefault();press(-1)}
  else if(k==='Home'){e.preventDefault();aim=0;go(0)}else if(k==='End'){e.preventDefault();aim=beats.length-1;go(aim)}
  else if(k==='Escape')shut();else if(k==='w')open?shut():show();
  else if(k==='h')document.body.classList.toggle('quiet')});
addEventListener('pointermove',e=>{if(e.pointerType==='mouse'){mouse=[e.clientX,e.clientY];gsap.to(tilt,{0:e.clientX/W-.5,1:e.clientY/H-.5,duration:1.1,ease:'power2.out',overwrite:true})}},{passive:true});
document.addEventListener('pointerleave',()=>mouse=[-999,-999]);
function stop(){if(auto){clearTimeout(auto);auto=null;$('#play').textContent='Play it through'}}
$('#play').onclick=()=>{if(auto)return stop();$('#play').textContent='Pause';if(Ts>beats.length-1.3){aim=0;go(0,.9)}const step=()=>{const s=STOPS();if(aim>=s[s.length-1]-.03)return stop();hop(1);const b=beats[Math.floor(aim)].id;auto=setTimeout(step,b==='people'?8600:b==='read'?13000:b==='flip'?5200:b==='fit'||b==='want'||b==='bench'||b==='desk'?7000:5600)};auto=setTimeout(step,1200)};
$('#kd').onclick=()=>press(1);$('#ku').onclick=()=>press(-1);
$('.me').onclick=e=>{e.preventDefault();aim=0;go(0)};

/* ---------- start ---------- */
function boot(){
  if(ok){try{P=prog(VP,FP);L=prog(VL,FL)}catch(e){console.error(e);ok=false}}
  LV=Q.has('q')?+Q.get('q'):innerWidth<=820?2:(navigator.hardwareConcurrency||8)<4?1:0;STEP=+Q.get('step')||LVS[LV];
  size();dyeSize();if(ok)buffers();trial();rail();lenisOn();document.body.dataset.q=LV;
  if(Q.has('at')){const t=+Q.get('at');scrollTo(0,TToY(t));T=Ts=aim=t}else T=Ts=aim=yToT(scrollY);
  addEventListener('resize',()=>{const t=T;size();dyeSize();still=0;rail();scrollTo(0,TToY(t))});
  sortDeals(0);again=performance.now()+4000;requestAnimationFrame(frame);document.documentElement.classList.add('ready');
  /* draw each step once while nobody is looking, so the first visit doesn't stutter */
  const warm=()=>beats.forEach((b,i)=>setTimeout(()=>{if(b.v||Math.abs(T-Ts)>1e-3)return;const e=b.e.style;e.visibility='visible';e.opacity=.002;requestAnimationFrame(()=>requestAnimationFrame(()=>{if(!b.v){e.visibility='hidden';e.opacity=0}}))},250+i*55));
  (document.fonts&&document.fonts.ready||Promise.resolve()).then(warm)}
if('scrollRestoration' in history)history.scrollRestoration='manual';
boot();
