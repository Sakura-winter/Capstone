# E = reports an empirical evaluation; R = real (non-synthetic) applicant data or field setting; N = sample/data size reported
Q = {
'baxi2026':(1,0,0),'ponce2026injection':(1,0,0),'zhang2026measuring':(1,1,1),'mu2026security':(1,1,1),
'akdemir2025understanding':(1,1,0),'augey2026rapids':(1,1,1),'aminou2026detecting':(1,0,0),'barach2026resumeshield':(1,0,1),'wirth2026trojan':(1,0,0),
'basir2026keyword':(1,0,1),'kumar2026earinet':(1,0,1),'samadi2021attacks':(1,0,0),
'wiles2025algorithmic':(1,1,1),'galdin2025making':(1,1,0),'cui2025signaling':(1,1,0),'cowgill2026cheapen':(1,0,0),'wingate2025signals':(1,1,1),
'vaishampayan2025generated':(1,1,1),'patel2026comparative':(1,0,0),'loizidou2026corpus':(1,1,1),'howard2026employer':(1,0,1),'tian2025assessing':(1,0,1),
'weiss2022effects':(1,0,0),'ronnqvist2026recruiter':(1,0,0),'stoinea2026chatgpt':(1,1,0),'leininger2026fairness':(1,1,0),
'elsakran2026falsehoods':(1,0,0),
'cohen2025two':(1,1,0),'qian2026screening':(0,0,0),
'patel2026phantom':(0,0,0),'ussher2024zero':(0,0,0),'kumar2022blockchain':(0,0,0),'abdelminaam2021hrchat':(0,0,0),'amsalakshmi2025fraud':(1,0,0),
'khan2026ssi':(0,0,0),'raut2026xai':(1,0,0),
'suen2023comparing':(1,1,1),'suen2024ai':(1,1,1),'lee2025socially':(1,0,1),'lopez2026behavioveri':(0,0,0),'canagasuriam2024chatgpt':(1,0,1),
'ng2026applicants':(1,0,1),'lukacik2024design':(1,0,1),'langer2020anybody':(1,0,1),'suen2023revealing':(1,1,0),'hung2026behavioral':(1,1,1),
'gewald2026voice':(1,0,0),'quinn2026iris':(1,0,0),'twyman2018deception':(0,0,0),'holtrop2025validity':(0,0,0),'mirowska2025consideration':(0,0,0),
'dunlop2026forbid':(0,0,0),'lievens2024effects':(0,0,0),
}
Q.update({
'panchal2026secureresume':(1,0,1),'zhan2026calibration':(1,1,0),'xu2025self':(1,0,0),'ebling2026when':(1,0,1),'du2026llm':(1,1,0),
'santhosh2026truthfulness':(0,0,0),'ashlagi2026evaluation':(0,0,0),'yamashita2024fake':(1,1,0),'yamashita2025careers':(1,1,0),
'bableshwar2026identity':(0,0,0),'lozada2026deepfake':(0,0,0),'adhilakshmi2026falsified':(1,0,0),'effendy2026blockchain':(0,0,0),
'dong2025construction':(1,0,0),'dharrshan2026originality':(0,0,0),'babayev2026uncertainty':(0,0,0),'hickman2025fake':(1,0,1),
'holtrop2019predicting':(1,0,1),'hypsova2025thermal':(1,0,1),'junicic2024multimodal':(1,0,1),'speer2026open':(1,0,0),
'hickman2024performance':(1,0,0),'hickman2025base':(1,0,0),'feeney2026multimodal':(1,0,1),'robie2026forced':(1,0,1),
'robie2026psychopathy':(1,0,1),'robie2026candidate':(1,1,1),'kanala2026confidence':(0,0,0),'vermilion2026unmasking':(1,0,1),'abrantes2026performing':(1,0,0),'erceg2026blockchain':(1,1,0),
})
COI={'wiles2025algorithmic','basir2026keyword','howard2026employer','augey2026rapids','akdemir2025understanding','santhosh2026truthfulness'}
TARGET = {  # scorer families studied
'Keyword / sparse':['basir2026keyword','samadi2021attacks','zhan2026calibration'],
'Embedding / learned matcher':['samadi2021attacks','kumar2026earinet','yamashita2024fake','du2026llm','panchal2026secureresume','leininger2026fairness'],
'LLM screener':['baxi2026','ponce2026injection','zhang2026measuring','mu2026security','akdemir2025understanding','augey2026rapids','aminou2026detecting','barach2026resumeshield','wirth2026trojan','basir2026keyword','vaishampayan2025generated','patel2026comparative','panchal2026secureresume','xu2025self','ebling2026when','babayev2026uncertainty'],
'Human evaluator':['elsakran2026falsehoods','santhosh2026truthfulness','wiles2025algorithmic','galdin2025making','cui2025signaling','cowgill2026cheapen','wingate2025signals','tian2025assessing','weiss2022effects','ronnqvist2026recruiter','stoinea2026chatgpt','howard2026employer'],
'AI-assessed interview / test':['suen2023comparing','suen2024ai','lee2025socially','lopez2026behavioveri','canagasuriam2024chatgpt','ng2026applicants','lukacik2024design','langer2020anybody','suen2023revealing','hung2026behavioral','gewald2026voice','quinn2026iris','twyman2018deception','hickman2025fake','holtrop2019predicting','hypsova2025thermal','junicic2024multimodal','speer2026open','hickman2024performance','hickman2025base','feeney2026multimodal','robie2026forced','robie2026psychopathy','robie2026candidate','kanala2026confidence','vermilion2026unmasking','abrantes2026performing'],
'Verification / identity':['patel2026phantom','ussher2024zero','kumar2022blockchain','abdelminaam2021hrchat','amsalakshmi2025fraud','khan2026ssi','raut2026xai','yamashita2025careers','bableshwar2026identity','lozada2026deepfake','adhilakshmi2026falsified','effendy2026blockchain','dong2025construction','dharrshan2026originality','erceg2026blockchain'],
}
