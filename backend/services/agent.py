import os, re
from db import get_connection
from services.property_service import list_properties

SYSTEM_PROMPT = 'You are a helpful Regina rental inquiry assistant. Use only database listing data and tell users to contact/book through the original listing URL.'

def parse_preferences(question):
    q=question.lower(); f={}
    m=re.search(r'(under|below|less than|max|maximum)\s*\$?\s*(\d{3,5})',q)
    if m: f['max_price']=m.group(2)
    b=re.search(r'(\d+)\s*[- ]?\s*(bed|bedroom|br)',q)
    if b: f['bedrooms']=b.group(1)
    if any(x in q for x in ['pet','dog','cat']): f['pet_friendly']='true'
    if any(x in q for x in ['parking','garage']): f['parking']='true'
    for area in ['downtown','south','east','west','north','harbour landing','cathedral','central']:
        if area in q: f['location']=area
    return f

def save_inquiry(question, answer, ids):
    conn=get_connection(); conn.execute('INSERT INTO inquiries (question,answer,matched_property_ids) VALUES (?,?,?)',(question,answer,','.join(map(str,ids)))); conn.commit(); conn.close()

def local_agent_answer(question):
    filters=parse_preferences(question); matches=list_properties(filters)[:5]
    if not matches:
        matches=list_properties({})[:5]
        answer='I could not find an exact match, but here are available Regina rentals to compare.'
    else:
        answer=f'I found {len(matches)} listing(s) that match your request.'
    if matches:
        answer += '\n' + '\n'.join([f"- {p['title']} from {p['company_name']}: ${p['rent_price']}/month, {p['bedrooms']} bed, {p['location']}. Use the original listing link to contact/book viewing." for p in matches])
    save_inquiry(question, answer, [p['id'] for p in matches])
    return {'answer':answer,'matches':matches,'filters_used':filters,'agent_type':'local_rule_based'}

def gemini_agent_answer(question):
    if os.getenv('ENABLE_GEMINI','false').lower()!='true' or not os.getenv('GEMINI_API_KEY'):
        return local_agent_answer(question)
    try:
        import google.generativeai as genai
        filters=parse_preferences(question); matches=list_properties(filters)[:8]
        ctx='\n'.join([f"{p['id']}. {p['title']} | {p['company_name']} | {p['location']} | ${p['rent_price']} | {p['bedrooms']} bed | pets: {p['pet_policy']} | parking: {p['parking']} | {p['source_url']}" for p in matches])
        genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
        model=genai.GenerativeModel('gemini-1.5-flash')
        response=model.generate_content(SYSTEM_PROMPT+'\nUser question: '+question+'\nListings:\n'+ctx)
        answer=response.text or 'I found listings, but could not generate a detailed response.'
        save_inquiry(question, answer, [p['id'] for p in matches])
        return {'answer':answer,'matches':matches,'filters_used':filters,'agent_type':'gemini'}
    except Exception:
        return local_agent_answer(question)

def answer_question(question):
    if not question or not question.strip():
        return {'answer':'Please ask a rental question, such as: Find 2 bedroom apartments under $1500 with parking.','matches':[],'filters_used':{},'agent_type':'validation'}
    return gemini_agent_answer(question.strip())
