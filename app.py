"""Smart Plant Disease Detection — Bengali farmer-friendly web interface."""
import hashlib
import base64
import json
import logging
from html import escape
import streamlit as st
from engine import ROOT, load_image, load_model, classify
from policy import MIN_SCORE, MIN_CROP_SCORE, MIN_MARGIN
from crop_router import load_router, suggest_crop
from crop_selection import crop_options, can_assess
from input_guard import contains_face
POLICY = json.loads((ROOT / "reliability_evaluation.json").read_text(encoding="utf-8"))

st.set_page_config(page_title='Smart Plant Disease Detection', page_icon='🌿', layout='wide')
KB = json.loads((ROOT / 'knowledge_base.json').read_text(encoding='utf-8'))
CROPS = {'Rice': 'ধান', 'Tomato': 'টমেটো'}
# Plain-language Bengali translations of the source-linked knowledge base.
BN = {
 'rice_blast': {'name':'ধানের ব্লাস্ট রোগ','tag':'ছত্রাকজনিত রোগ','summary':'পাতায় লম্বাটে দাগ, মাঝখানে ফ্যাকাশে রং দেখা দিতে পারে।','cause':'এক ধরনের ছত্রাকের (Pyricularia oryzae) সংক্রমণে এই রোগ হয়।','symptoms':'পাতায় দুই মাথা সরু লম্বাটে দাগ দেখা দিতে পারে। দাগের মাঝখান ফ্যাকাশে এবং চারপাশ গাঢ় হয়।','management':['কৃষি কর্মকর্তাকে পাতা দেখিয়ে রোগটি নিশ্চিত করুন। অন্য উৎসের ছবিতে মডেল অনেক সুস্থ ধানকেও ভুল করে ব্লাস্ট বলেছে।','আশপাশের গাছ নজরে রাখুন। অতিরিক্ত নাইট্রোজেন সার ব্যবহার এড়িয়ে চলুন।'],'prevention':['স্থানীয়ভাবে সুপারিশ করা রোগসহনশীল জাত ব্যবহার করুন এবং সুষম সার প্রয়োগ করুন।']},
 'rice_tungro': {'name':'ধানের টুংরো রোগ','tag':'ভাইরাসজনিত রোগ','summary':'পাতা হলুদ বা কমলা হতে পারে, গাছের বৃদ্ধি কমে যেতে পারে।','cause':'দুটি ভাইরাস (RTBV ও RTSV) এই রোগের সঙ্গে জড়িত। সবুজ পাতাফড়িংয়ের মাধ্যমে ছড়ায়।','symptoms':'পাতা হলুদ-কমলা হতে পারে, গাছ খাটো থাকে এবং কুশির সংখ্যা কমতে পারে।','management':['কৃষি কর্মকর্তার মাধ্যমে রোগ নিশ্চিত করুন। সবুজ পাতাফড়িং ও আশপাশের আক্রান্ত গাছ নজরে রাখুন।','পাতাফড়িং নিয়ন্ত্রণের স্থানীয় উপযোগী পদ্ধতি সম্পর্কে কৃষি কর্মকর্তার পরামর্শ নিন।'],'prevention':['স্থানীয়ভাবে সুপারিশ করা রোগসহনশীল জাত ব্যবহার করুন এবং জমিতে নিজে থেকে গজানো ধান নিয়ন্ত্রণ করুন।']},
 'rice_healthy': {'name':'ধানের পাতা আপাতদৃষ্টিতে সুস্থ','tag':'পর্যবেক্ষণ প্রয়োজন','summary':'মডেল পরিচিত রোগের লক্ষণ খুঁজে পায়নি; তবু পুরো গাছ পরীক্ষা করুন।','cause':'মডেল তার পরিচিত রোগের মতো কোনো ধরন পায়নি। এতে গাছ সম্পূর্ণ সুস্থ প্রমাণিত হয় না।','symptoms':'দেখতে সুস্থ পাতাতেও শুরুর দিকের সংক্রমণ বা মডেলের অজানা রোগ থাকতে পারে।','management':['পুরো গাছ ও আশপাশের ফসল দেখুন। সমস্যা থাকলে কৃষি কর্মকর্তার পরামর্শ নিন।'],'prevention':['নিয়মিত ফসল পর্যবেক্ষণ করুন এবং স্থানীয় কৃষি নির্দেশনা মেনে পরিচর্যা করুন।']},
 'tomato_bacterial_spot': {'name':'টমেটোর ব্যাকটেরিয়াজনিত দাগ','tag':'ব্যাকটেরিয়াজনিত রোগ','summary':'পাতায় ছোট কালচে বা ভেজা ধরনের দাগ হতে পারে।','cause':'Xanthomonas নামের ব্যাকটেরিয়ার সংক্রমণে হয়। আক্রান্ত চারা ও পানির ছিটায় ছড়াতে পারে।','symptoms':'পাতায় ছোট কালচে বা পানিতে ভেজার মতো দাগ, কখনও হলদে রং দেখা যায়। ফলেও দাগ হতে পারে।','management':['ব্যবস্থা নেওয়ার আগে কৃষি কর্মকর্তার মাধ্যমে রোগটি নিশ্চিত করুন।','গাছ ভেজা থাকলে নাড়াচাড়া এড়িয়ে চলুন। পানির ছিটা কমান এবং ব্যবহৃত কৃষি সরঞ্জাম পরিষ্কার রাখুন।'],'prevention':['রোগমুক্ত বীজ বা চারা ব্যবহার করুন। ফসলের অবশিষ্টাংশ যথাযথভাবে ব্যবস্থাপনা করুন।']},
 'tomato_spotted_wilt': {'name':'টমেটোর স্পটেড উইল্ট রোগ','tag':'ভাইরাসজনিত রোগ','summary':'পাতায় বাদামি দাগ, গাছ খাটো হওয়া বা ফলে গোলাকার দাগ দেখা দিতে পারে।','cause':'টমেটো স্পটেড উইল্ট ভাইরাসের কারণে হয়। থ্রিপস নামের ছোট পোকার মাধ্যমে ছড়ায়।','symptoms':'পাতায় তামাটে বা বাদামি রং, মরে যাওয়া অংশ, গাছের বৃদ্ধি কমে যাওয়া এবং ফলে গোলাকার দাগ দেখা দিতে পারে।','management':['বিশেষজ্ঞের মাধ্যমে ভাইরাসটি নিশ্চিত করুন। থ্রিপস পোকা নজরে রাখুন এবং সমন্বিত পোকা ব্যবস্থাপনার পরামর্শ নিন।'],'prevention':['স্থানীয়ভাবে উপযোগী রোগসহনশীল জাত বেছে নিন এবং ভাইরাসের আশ্রয় হতে পারে এমন আগাছা নিয়ন্ত্রণ করুন।']},
 'tomato_healthy': {'name':'টমেটোর পাতা আপাতদৃষ্টিতে সুস্থ','tag':'পর্যবেক্ষণ প্রয়োজন','summary':'পরিচিত রোগের ধরন পাওয়া যায়নি; অন্য পাতা ও ফল দেখুন।','cause':'মডেল তার পরিচিত রোগের কোনো ধরন পায়নি। তবে সংক্রমণ নেই, এমন নিশ্চয়তা নেই।','symptoms':'প্রথম দিকে সংক্রমণ দেখা নাও যেতে পারে। অন্য উৎসের পরীক্ষায় মডেল অনেক ব্যাকটেরিয়াজনিত দাগ শনাক্ত করতে পারেনি।','management':['অন্য পাতা ও ফল ভালো করে দেখুন। লক্ষণ থাকলে কৃষি কর্মকর্তার পরামর্শ নিন।'],'prevention':['পরিষ্কার ও রোগমুক্ত চারা ব্যবহার করুন এবং নিয়মিত ফসল পর্যবেক্ষণ করুন।']},
}
assert set(BN) == set(KB), 'Knowledge base label mismatch'

@st.cache_resource
def model():
    return load_model()

@st.cache_resource
def router():
    return load_router()

HERO_ART = base64.b64encode((ROOT / 'assets' / 'hero-crops.webp').read_bytes()).decode('ascii')

CSS = '<style>' + (ROOT / 'styles.css').read_text(encoding='utf-8') + '</style>'

def html(s):
    st.markdown(s, unsafe_allow_html=True)

html(CSS + '''<header class="brand"><div class="brand-main"><div class="logo" aria-hidden="true"><svg viewBox="0 0 48 48" fill="none"><path d="M24 40C24 20 33 7 44 6c1 18-5 29-20 30" fill="#8ebc5c"/><path d="M24 36C6 36 3 23 4 12c14 0 21 10 20 24" fill="#27734b"/><path d="M24 41V30l10-13M24 34 13 22" stroke="#174f35" stroke-width="2.4" stroke-linecap="round"/></svg></div><div class="brand-title">Smart Plant Disease Detection</div></div></header>
<section class="hero"><div class="hero-orbit" aria-hidden="true"></div><div class="hero-content"><div class="eyebrow">স্মার্ট কৃষি · সহজ সমাধানের পথে</div><h1>পাতার ছবি থেকেই<br><span>জানুন সম্ভাব্য সমস্যা।</span></h1><p>ধান বা টমেটোর পাতার ছবি দিন। সম্ভাব্য রোগের লক্ষণ, কারণ, করণীয় ও প্রতিরোধ সম্পর্কে জানুন।</p><div class="pills"><span>🌾 ধান</span><span>🍅 টমেটো</span></div></div><div class="hero-art"><img src="data:image/webp;base64,''' + HERO_ART + '''" alt="সবুজ পাতা, পাকা ধানের শীষ ও লাল টমেটো" /></div></section>''')
html('''<div class="quick-grid"><div class="stat"><div class="stat-icon">🌱</div><div><div class="stat-label">সমর্থিত ফসল</div><div class="stat-value">২টি</div><div class="stat-note">ধান ও টমেটো</div></div></div><div class="stat"><div class="stat-icon">📖</div><div><div class="stat-label">কৃষি তথ্য</div><div class="stat-value">সহজ করণীয়</div><div class="stat-note">লক্ষণ, কারণ ও প্রতিরোধ</div></div></div><div class="stat"><div class="stat-icon">◎</div><div><div class="stat-label">নিজস্ব পরীক্ষার নির্ভুলতা</div><div class="stat-value">86.56%</div></div></div></div>''')
scan, blog, evidence = st.tabs(['পাতা পরীক্ষা','কৃষি ব্লগ','গবেষণার ফলাফল'])


def reference(label):
    entry = BN[label]
    for title, field in [('কেন হতে পারে','cause'),('কী লক্ষণ দেখা যায়','symptoms'),('এখন কী করবেন','management'),('আগে থেকে কীভাবে প্রতিরোধ করবেন','prevention')]:
        value = entry[field]
        content = '<ul>'+''.join('<li>'+escape(v)+'</li>' for v in value)+'</ul>' if isinstance(value,list) else '<p>'+escape(value)+'</p>'
        html('<div class="guide-card"><b>'+title+'</b>'+content+'</div>')
    with st.expander('তথ্যসূত্র ও বিস্তারিত পড়ুন'):
        for name,url in KB[label]['sources']:
            st.markdown(f'- [{name}]({url})')
        st.caption('শিক্ষামূলক তথ্য; রোগ নিশ্চিত না করে কোনো চিকিৎসা করবেন না। রাসায়নিকের নাম বা মাত্রা নির্ধারণ করা হয়নি।')

with scan:
    st.warning('পরীক্ষামূলক সংস্করণ — ফসলের নাম প্রস্তাব করা হয়; মানুষের মুখ শনাক্ত হলে পরীক্ষা বন্ধ থাকে; তবে সব পাতাবিহীন ছবি, অজানা রোগ বা অন্য ফসল নির্ভরযোগ্যভাবে শনাক্ত করা যায় না। রোগের ফলাফল গবেষণামূলক।')
    st.subheader('পাতার ছবি পরীক্ষা করুন')
    html('<p class="scan-intro">পরিষ্কার ছবি দিন, ধান বা টমেটো বেছে ফসল নিশ্চিত করুন। প্রস্তাবের সঙ্গে না মিললে পরীক্ষা বন্ধ থাকবে। ফলাফল প্রাথমিক; চিকিৎসার আগে কৃষি কর্মকর্তার পরামর্শ নিন।</p>')
    html('<div class="steps"><div class="step"><b>১</b> পরিষ্কার ছবি দিন</div><div class="step"><b>২</b> ফসল নিশ্চিত করুন</div><div class="step"><b>৩</b> ফলাফল ও করণীয় দেখুন</div></div>')
    left,right = st.columns([1,1.08],gap='large')
    im,key = None,None
    with left:
        with st.container(border=True):
            html('<div class="section-label">০১ / আপনার পাতার ছবি</div>')
            image_source = st.radio(
                'ছবি দেওয়ার পদ্ধতি',
                ['upload', 'camera'],
                format_func=lambda mode: '📁 ছবি আপলোড করুন' if mode == 'upload' else '📷 ক্যামেরা দিয়ে ছবি তুলুন',
                horizontal=True, key='leaf_image_source'
            )
            if image_source == 'camera':
                st.caption('ব্রাউজারে ক্যামেরার অনুমতি দিন। একটি পাতার পরিষ্কার ছবি তুলে নিন। ক্যামেরা কাজ না করলে ছবি আপলোডের অপশন ব্যবহার করুন।')
                f = st.camera_input('পাতার ছবি তুলুন', key='leaf_camera_photo')
            else:
                f = st.file_uploader('পাতার ছবি আপলোড করুন (JPG, PNG, WebP; সর্বোচ্চ ১০ MB)', type=['jpg','jpeg','png','webp'], key='leaf_upload_photo')
            crop, suggested, digest = None, None, None
            if f is not None:
                try:
                    raw = f.getvalue()
                    im = load_image(raw)
                    digest = hashlib.sha256(raw).hexdigest()
                    st.image(im, caption='আপনার দেওয়া ছবি', use_container_width=True)
                except Exception:
                    im = None
                    st.error('ছবিটি খোলা যাচ্ছে না। সঠিক ফরম্যাটের পরিষ্কার ছবি দিন।')
                if im is not None:
                    try:
                        if contains_face(im):
                            st.warning('ছবিতে মানুষের মুখ শনাক্ত হয়েছে। শুধু ধান বা টমেটোর পাতার পরিষ্কার ছবি দিন। এই ছবির রোগ পরীক্ষা বন্ধ রয়েছে।')
                            im = None
                    except Exception:
                        logging.exception('Input face guard failed')
                        st.error('ছবি যাচাই করা যাচ্ছে না। আবার চেষ্টা করুন। আপাতত রোগ পরীক্ষা বন্ধ রয়েছে।')
                        im = None
                if im is not None:
                    try:
                        suggested, _ = suggest_crop(im, router())
                        st.info('মডেলের ফসলের প্রস্তাব (শুধু ধান ও টমেটোর মধ্যে): '+CROPS[suggested]+'। এটি নিশ্চিত শনাক্তকরণ নয়। ভুল ফসল নির্বাচন করলে সতর্কবার্তা দেখাবে এবং পরীক্ষা বন্ধ থাকবে। প্রস্তাবটি ভুল হলে অন্য ফসল / নিশ্চিত নই বেছে নিন।')
                    except Exception:
                        logging.exception('Crop router failed')
                        st.error('ফসলের প্রস্তাব দেওয়া যাচ্ছে না। পরীক্ষামূলক মডেল যাচাই করুন।')
            confirmed = False
            if im is not None and suggested is not None:
                choice = st.radio('নিজে ফসল নিশ্চিত করুন', crop_options(suggested), index=None,
                                  format_func=lambda x: CROPS.get(x,'অন্য ফসল / নিশ্চিত নই'),
                                  key='crop_choice_v5_'+image_source+'_'+digest, horizontal=True)
                if choice == 'Other':
                    st.info('এই ফসল বা ছবি সমর্থিত নয়। রোগের ফলাফল দেওয়া হবে না।')
                elif choice is not None and not can_assess(suggested, choice, True):
                    st.warning('মডেলের প্রস্তাব '+CROPS[suggested]+'; আপনি '+CROPS[choice]+' বেছে নিয়েছেন। ফসল মেলেনি, তাই পাতা পরীক্ষা বন্ধ আছে। প্রস্তাব সঠিক হলে সেটি বেছে নিন; না হলে অন্য ফসল / নিশ্চিত নই বেছে নতুন পরিষ্কার ছবি দিন।')
                elif choice is not None:
                    crop = choice
                    key = (crop, digest, image_source, 'conservative-2-face-guard')
                    confirmed = st.checkbox('আমি নিশ্চিত, এটি এই ফসলের একটি পাতার পরিষ্কার ছবি; জমি বা অন্য কোনো বস্তুর ছবি নয়।', key='confirm_v5_'+image_source+'_'+digest+'_'+crop)
                    confirmed = can_assess(suggested, choice, confirmed)
            if st.session_state.get('assessment_key') != key or not confirmed:
                st.session_state.pop('assessment',None); st.session_state.pop('assessment_key',None)
            if st.button('পাতা পরীক্ষা করুন',type='primary',use_container_width=True,disabled=not confirmed or crop is None) and can_assess(suggested, crop, confirmed):
                st.session_state.pop('assessment',None); st.session_state.pop('assessment_key',None)
                try:
                    with st.spinner('ছবি পরীক্ষা করা হচ্ছে…'):
                        session,meta = model(); result = classify(im,session,meta,crop)
                    st.session_state['assessment'] = result; st.session_state['assessment_key'] = key
                except Exception:
                    logging.exception('Inference failed')
                    st.error('ছবি পরীক্ষা করা যাচ্ছে না। মডেল ও সফটওয়্যার ইনস্টলেশন পরীক্ষা করুন।')
            st.caption('ছবি শুধু বর্তমান সেশনে ব্যবহার করা হয়। অ্যাপ ইচ্ছাকৃতভাবে ছবি সংরক্ষণ করে না।')
            with st.expander('ভালো ছবি তোলার সহজ নিয়ম'):
                st.write('পর্যাপ্ত আলোতে একটি পাতা পরিষ্কারভাবে তুলুন। ঝাপসা ছবি, অতিরিক্ত ছায়া বা একসঙ্গে অনেক পাতার ছবি এড়িয়ে চলুন। সঠিক ফসল বেছে নিন।')
    with right:
        with st.container(border=True):
            html('<div class="section-label">০২ / পরীক্ষার ফলাফল</div>')
            result = st.session_state.get('assessment') if key is not None and confirmed and st.session_state.get('assessment_key')==key else None
            if result is None:
                html('<div class="empty"><div class="empty-icon">🍃</div><strong>আপনার ফলাফল এখানে দেখা যাবে</strong><p>পাতার ছবি আপলোড করুন অথবা ক্যামেরা দিয়ে তুলুন, ফসল নিশ্চিত করে পাতা পরীক্ষা করুন বাটনে চাপুন।</p></div>')
            elif result['label']=='inconclusive':
                reason = {
                    'low_score':'মডেলের অনুমানের স্কোর যথেষ্ট নয় (৮০% এর নিচে)।',
                    'crop_mismatch':'মডেলের অনুমান আপনার নির্বাচিত ফসলের সঙ্গে মেলেনি।',
                    'crop_uncertain':'ছবিটি নির্বাচিত ফসলের কি না, মডেল যথেষ্ট নিশ্চিত নয়।',
                    'close_predictions':'মডেলের প্রথম দুই অনুমানের স্কোর খুব কাছাকাছি।',
                    'healthy_unconfirmed':'মডেল সুস্থ পাতার ধরন অনুমান করলেও রোগ নেই বলে নিশ্চিত করা যায় না। তাই সুস্থতার ফলাফল দেওয়া হচ্ছে না।'
                }.get(result['reason'],'ছবিটি থেকে নির্ভরযোগ্য ফলাফল দেওয়া যাচ্ছে না।')
                html('<div class="result uncertain"><span class="tag">আরও যাচাই প্রয়োজন</span><h3>নিশ্চিত করে বলা যাচ্ছে না</h3><p>'+escape(reason)+'</p></div>')
                st.info('সঠিক ফসল বেছে একটি পাতার পরিষ্কার ছবি দিন। পাতায় হলুদ দাগ, পোড়া অংশ বা অন্য সমস্যা থাকলে কৃষি কর্মকর্তাকে দেখান। এই ফলাফলে কোনো নির্দিষ্ট রোগের চিকিৎসা দেওয়া হচ্ছে না।')
            else:
                label = result['label']; entry = BN[label]; healthy = label.endswith('_healthy')
                html('<div class="result '+('' if healthy else 'disease')+'"><span class="tag">'+('আপাতদৃষ্টিতে সুস্থ' if healthy else 'সম্ভাব্য সমস্যা')+'</span><h3>'+escape(entry['name'])+'</h3><p>'+escape(KB[label]['name'])+' · '+escape(CROPS[crop])+'</p><p>'+escape(entry['summary'])+'</p></div>')
                score = float(result['score']); score_text = '>99.9%' if score>.999 else f'{score:.1%}'
                html(f'<div class="score"><span>মডেলের অনুমানের স্কোর</span><strong>{escape(score_text)}</strong></div><div class="track"><div class="fill" style="width:{score*100:.3f}%"></div></div>')
                st.caption('স্কোর রোগটি সত্য হওয়ার সম্ভাবনা বা নিশ্চয়তা নয়।')
                st.warning('ফলাফল নিশ্চিত নয়। দেখতে সুস্থ হলেও রোগ থাকতে পারে। ব্যবস্থা নেওয়ার আগে পুরো গাছ পরীক্ষা ও কৃষি কর্মকর্তার পরামর্শ নিন।')
                st.markdown('**রোগ সম্পর্কে সহজ তথ্য ও করণীয়**')
                reference(label)
            if result is not None:
                with st.expander('সব শ্রেণির মডেল স্কোর (গবেষণার জন্য; এগুলো রোগ নির্ণয় নয়)'):
                    for label,score in result['scores'].items():
                        st.write(f"{BN[label]['name']}: {score:.1%}")
    st.caption('সতর্ক ফলাফল নীতি: সুস্থতার নিশ্চয়তা দেওয়া হয় না। অন্যান্য ফসল, অজানা রোগ ও পাতাবিহীন ছবি নির্ভরযোগ্যভাবে শনাক্ত করা যায় না। আলাদা পরীক্ষামূলক ফসল প্রস্তাব মডেল আছে; ফসলের প্রস্তাব ও ব্যবহারকারীর নির্বাচন মিলতে হবে। এটি অপরিচিত ছবি প্রত্যাখ্যানের নিশ্চয়তা নয়।')

with blog:
    html('<div class="article-head"><div class="eyebrow">কৃষি জ্ঞানকোষ</div><h3>ফসলের সমস্যা চিনুন, সঠিক সময়ে যত্ন নিন।</h3><p>ধান ও টমেটোর রোগের লক্ষণ, কারণ এবং প্রাথমিক করণীয় সম্পর্কে সহজ বাংলায় পড়ুন।</p></div>')
    group = st.radio('কোন ফসল সম্পর্কে জানতে চান?', ['Rice','Tomato'], format_func=lambda x:CROPS[x],horizontal=True,key='blog_crop')
    labels = [k for k in KB if KB[k]['crop']==group]
    for col,label in zip(st.columns(3),labels):
        with col:
            entry = BN[label]
            html('<article class="blog-card"><div class="blog-top '+('tomato' if group=='Tomato' else '')+'"><span>'+escape(entry['tag'])+'</span><span>'+('🌾' if group=='Rice' else '🍅')+'</span></div><div class="blog-body"><h3>'+escape(entry['name'])+'</h3><p>'+escape(entry['summary'])+'</p></div></article>')
            if st.button('বিস্তারিত পড়ুন',key='article_'+label,use_container_width=True):
                st.session_state['topic_'+group]=label
    st.divider()
    selected = st.selectbox('পড়ার বিষয় নির্বাচন করুন',labels,format_func=lambda x:BN[x]['name'],key='topic_'+group)
    html('<div class="article-head"><div class="eyebrow">'+escape(BN[selected]['tag'])+'</div><h3>'+escape(BN[selected]['name'])+'</h3><p>'+escape(KB[selected]['name'])+'</p></div>')
    st.info('তথ্যটি শিক্ষামূলক। রোগ নিশ্চিত না করে চিকিৎসা শুরু করবেন না।')
    reference(selected)

with evidence:
    st.subheader('মডেলের পরীক্ষার ফলাফল')
    st.warning('এটি গবেষণামূলক প্রাথমিক পরীক্ষা, চূড়ান্ত রোগ নির্ণয় নয়। অন্য উৎসের ছবিতে নির্ভুলতা ছিল ধানে 64.47% ও টমেটোতে 63.25% (দুইটি শ্রেণি করে)। বেশি মডেল স্কোর হলেও ভুল হতে পারে। চিকিৎসার আগে কৃষি কর্মকর্তার পরামর্শ নিন।')
    html('<div class="evidence-summary"><strong>২টি ফসল · ৬টি শ্রেণি</strong><p>চারটি রোগ ও দুইটি সুস্থ পাতার শ্রেণি; নিজস্ব পরীক্ষায় আলাদা রাখা ৪২৪টি ছবি। সুস্থ পাতার অনুমান বর্তমান সতর্ক নীতিতে নিশ্চিত ফলাফল হিসেবে দেখানো হয় না।</p></div>')
    st.caption('MobileNetV2 · ONNX Runtime · CPU inference · পুরোনো বেঞ্চমার্ক: ৫০% স্কোর সীমা')
    a,b=st.columns(2,gap='large')
    with a:
        with st.container(border=True):
            st.markdown('**বিভিন্ন পরীক্ষায় নির্ভুলতা**')
            for name,value,n,ext in [('Custom CNN · নিজস্ব পরীক্ষা',79.25,424,False),('MobileNetV2 · নিজস্ব পরীক্ষা',86.56,424,False),('অন্য উৎস · ধান',64.47,425,True),('অন্য উৎস · টমেটো',63.25,400,True)]:
                html(f'<div class="bar-label"><span>{name}</span><span>{value:.2f}%</span></div><div class="track"><div class="fill {"ext" if ext else ""}" style="width:{value}%"></div></div><div class="bar-note">{n}টি ছবি · {"২টি শ্রেণি" if ext else "৬টি শ্রেণি"}</div>')
    with b:
        with st.container(border=True):
            st.markdown('**অনিশ্চিত ফলাফল বাদ দিলে — নিজস্ব পরীক্ষা**')
            st.metric('গ্রহণ করা ফলাফলের নির্ভুলতা','92.53%')
            st.metric('যত ভাগ ছবিতে ফলাফল গ্রহণ করা হয়েছে','88.44%')
            st.caption('৪২৪টির মধ্যে ৩৪৭টি সঠিক, ২৮টি ভুল গ্রহণ করা ফলাফল এবং ৪৯টি অনিশ্চিত।')
            st.markdown('**অন্য উৎসে গ্রহণ করা ফলাফলের নির্ভুলতা**')
            st.write('ধান: 64.51% · টমেটো: 64.94%')
    st.warning('পরীক্ষাগুলোর শ্রেণি এক নয়। PlantVillage নিয়ন্ত্রিত পরিবেশের ছবি, মাঠপর্যায়ের পরীক্ষা নয়। ৫০% স্কোর সীমা অন্য উৎসের ভুল যথেষ্ট কমাতে পারেনি। ছবির উৎসের পূর্ণ স্বাধীনতা ও সরাসরি ছবি পর্যালোচনা অসম্পূর্ণ। টুংরো ও স্পটেড উইল্টের অন্য উৎসে পরীক্ষা করা হয়নি।')
    st.divider()
    st.subheader('নতুন সতর্ক ফলাফল নীতি')
    st.write('শুধু সম্ভাব্য রোগ দেখাতে সর্বনিম্ন মডেল স্কোর ৮০%, নির্বাচিত ফসলের সম্মিলিত স্কোর ৯০%, প্রথম ও দ্বিতীয় অনুমানের ব্যবধান ৩০ শতাংশ পয়েন্ট এবং ফসলের মিল প্রয়োজন। সুস্থ পাতার অনুমানেও নিশ্চিত ফলাফল দেওয়া হয় না।')
    for k,name in [('validation','ভ্যালিডেশন'),('internal_test','আগের নিজস্ব পরীক্ষা'),('external_rice','আগের অন্য উৎস · ধান'),('external_tomato','আগের অন্য উৎস · টমেটো')]:
        m=POLICY['datasets'][k]['new']
        st.write(f"**{name}:** {m['correct']}/{m['accepted']} গ্রহণ করা ফলাফল সঠিক ({m['accepted_accuracy']:.1%}); মোট {m['n']} ছবির মধ্যে {m['coverage']:.1%} ছবিতে সম্ভাব্য রোগ দেখানো হয়েছে।")
    st.warning('নতুন নীতির হিসাব আগের সংরক্ষিত স্কোর থেকে করা হয়েছে; এগুলো নতুন স্বাধীন পরীক্ষা নয়। বেশি ছবি অনিশ্চিত হয়। মডেলের মূল নির্ভুলতা পরিবর্তিত হয়নি। অন্য ফসল বা অজানা রোগ শনাক্ত করার আলাদা মডেল নেই।')
    st.caption('ফসলের অমিল যাচাই ওয়েবসাইটের অতিরিক্ত সুরক্ষা। এই মডেল কৃষি বিশেষজ্ঞের বিকল্প নয়।')

html('<div class="footer-line">© 2026 Smart Plant Disease Detection | Academic ML Project | Batch: E-104, DIU</div>')
