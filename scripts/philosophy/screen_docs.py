from review import *
seen=set(Path('queue').read_text().split()) if Path('queue').exists() else set()
with open('queue','a') as f:
 for key,info,code,s in shortlist():
    if key in seen:continue
    if code=='-' and not re.search(r'philosophy|ethics|philosophical',s[:210],re.I):continue
    if not re.search(r'grade[s]?\b|grading|[0-9] ?%|midterm|final exam|final paper',s,re.I):continue
    if re.search(r'course catalog|courses offered|lecture \d+ -|job market|in workflow|course descriptions|major requirements|program review|department of political|curriculum vitae|core curriculum|degree requirements|sample exam|exam review|course brochure',s[:230],re.I):continue
    print(key,file=f)
    print(key[:4],s[:55])
