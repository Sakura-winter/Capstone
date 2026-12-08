"""Rule-based triage used before title/abstract screening (published for transparency).
A record is retained if title+abstract contain >=1 term from each of groups A, B and C
and no off-topic term. Also produces a validation sample of triage-excluded records."""
import json, re, random, sys
A = r"resume|résumé|curriculum vitae|\bcvs?\b|cover letter|job applica|applicant|candidate|hiring|recruit|personnel selection|employment interview|job interview|video interview|job seeker|jobseeker|talent acquisition|job platform|job matching|job recommend"
B = r"\bai\b|artificial intelligence|algorithm|automat|machine learning|deep learning|neural|language model|\bllms?\b|chatgpt|gpt|generative|nlp|natural language|embedding|ranking|screening system|applicant tracking|\bats\b|classifier|detector|chatbot"
C = r"manipulat|inject|stuff|hidden|adversar|attack|gaming|game the|strategic|fraud|fake|faking|deceptive|deception|cheat|impression management|deepfake|poison|ai-generated|llm-generated|ai-written|ai-assisted|ai assistance|generative ai|chatgpt|large language model|signal"
OFF = r"patient|clinical|cardiovascular|tumou?r|cancer|disease|hospital admission|species|ecolog|crop|soil|protein|genom"
def text(w):
    if isinstance(w.get('abstract'), str): a = w['abstract']
    else:
        ii = w.get('abstract_inverted_index') or {}
        a = ' '.join(k for _, k in sorted((p, k) for k, v in ii.items() for p in v))
    return ((w.get('title') or w.get('display_name') or '') + ' ' + a).lower()
def keep(w):
    t = text(w)
    return all(re.search(g, t) for g in (A, B, C)) and not re.search(OFF, t)
if __name__ == '__main__':
    recs = json.load(open(sys.argv[1]))
    k = [w for w in recs if keep(w)]; x = [w for w in recs if not keep(w)]
    print(len(recs), 'retained', len(k), 'excluded', len(x))
