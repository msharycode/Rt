import re
from urllib.parse import urlencode

GREETING='السلام عليكم ورحمة الله وبركاته'
PHONE='966567365718'

def whatsapp_message(subject='قطع الغيار والخدمات'):
    first=str(subject).splitlines()[0].strip()
    first=re.sub(r'^السلام عليكم[،,.\s]*','',first)
    first=re.sub(r'^(?:أود الاستفسار عن|أود التواصل مع|استفسار عن)\s*','',first)
    first=re.sub(r'\s+لدى (?:شركة )?اتحاد النظم التجارية\.?$','',first)
    first=first.rstrip(' .،') or 'قطع الغيار والخدمات'
    reference=re.search(r'\bRT-[A-Z0-9-]+\b',str(subject))
    if reference and reference.group() not in first:
        first+=' (مرجع الصورة: '+reference.group()+')'
    return GREETING+'\nاستفسار عن '+first

def whatsapp_link(subject='قطع الغيار والخدمات'):
    return 'https://api.whatsapp.com/send?'+urlencode({'phone':PHONE,'text':whatsapp_message(subject)})
