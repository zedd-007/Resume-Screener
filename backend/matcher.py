import re
import spacy
from spacy.matcher import PhraseMatcher
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# one line per skill: display name first, then other spellings
SKILLS = """python|java|javascript|typescript|c++|sql|react|reactjs,react.js|node.js|flask|fastapi|django
machine learning|ml|deep learning|neural networks,neural network|computer vision|natural language processing|nlp
pytorch|tensorflow|keras|scikit-learn|sklearn,scikit learn|pandas|numpy|opencv|matplotlib|hugging face
transformers|bert|spacy|large language models|llm,llms|retrieval augmented generation|rag
data analysis|data analytics|data preprocessing|data cleaning|feature engineering|model evaluation
regression|classification|predictive modelling|predictive modeling|statistics|git|github|docker|kubernetes
aws|azure|google cloud|gcp|linux|rest api|rest apis,restful api|ci/cd|mlops|model deployment|deploying models
streamlit|jupyter|power bi|tableau|excel|communication|teamwork|collaboration|problem solving|problem-solving"""
ALIASES = {"ml": "machine learning", "reactjs": "react", "sklearn": "scikit-learn",
           "nlp": "natural language processing", "llm": "large language models",
           "rag": "retrieval augmented generation", "gcp": "google cloud",
           "neural networks": "deep learning", "rest apis": "rest api",
           "data analytics": "data analysis", "predictive modeling": "predictive modelling",
           "deploying models": "model deployment", "problem-solving": "problem solving",
           "collaboration": "teamwork"}

nlp = spacy.blank("en")  # tokenizer only: small enough for free hosting
matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
for term in re.split(r"[|,\n]", SKILLS):
    matcher.add(ALIASES.get(term, term), [nlp.make_doc(term)])

def skills_in(text):
    doc = nlp(" ".join(text.split()))
    return {nlp.vocab.strings[i] for i, _, _ in matcher(doc)}

def analyse(resume, job):
    have, want = skills_in(resume), skills_in(job)
    vec = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), sublinear_tf=True)
    m = vec.fit_transform([resume, job])
    similarity = float(cosine_similarity(m[0], m[1])[0, 0])
    coverage = len(have & want) / len(want) if want else None
    # too few skills makes coverage meaningless, so give no score
    score = 0.7 * coverage + 0.3 * similarity if len(want) >= 3 else None
    shared = m[0].multiply(m[1]).toarray()[0]
    terms = vec.get_feature_names_out()
    top = [terms[i] for i in shared.argsort()[::-1][:10] if shared[i] > 0]
    return {"score": None if score is None else round(score * 100), "similarity": round(similarity * 100),
            "coverage": None if coverage is None else round(coverage * 100),
            "matched": sorted(have & want), "missing": sorted(want - have), "keywords": top}
