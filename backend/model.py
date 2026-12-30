"""Recommendation logic: TF-IDF + cosine similarity."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import precision_recall_fscore_support
from sklearn.metrics.pairwise import cosine_similarity

# name: (required skills, interests, education, courses, roadmap)
CAREERS = {
 "Software Developer": ("python,java,c++,data structures,algorithms,oop,git,sql",
  "building applications,problem solving,coding", "B.Tech / BCA / MCA",
  "Data Structures and Algorithms; Object-Oriented Programming; Git and GitHub",
  "Learn one language well > Practise DSA > Build 3 projects > Apply for internships"),
 "Data Analyst": ("excel,sql,python,statistics,power bi,tableau,data visualization,pandas",
  "analysing data,business insights,reporting", "Any degree with maths or statistics",
  "Advanced Excel; SQL for Analytics; Power BI or Tableau",
  "Master Excel and SQL > Learn a BI tool > Build dashboards > Publish a portfolio"),
 "Data Scientist": ("python,statistics,machine learning,pandas,numpy,sql,probability,data visualization",
  "analysing data,research,mathematics,prediction", "B.Tech / B.Sc / M.Sc",
  "Statistics and Probability; Python for Data Science; Applied Machine Learning",
  "Learn statistics > Python and pandas > ML models > End-to-end case studies"),
 "Machine Learning Engineer": ("python,machine learning,deep learning,tensorflow,pytorch,docker,algorithms,numpy",
  "artificial intelligence,automation,research", "B.Tech / M.Tech in CS or related",
  "Machine Learning; Deep Learning; MLOps and Model Deployment",
  "Python and maths > Core ML > Deep learning > Deploy models with Docker"),
 "Web Developer": ("html,css,javascript,react,node.js,git,sql,responsive design",
  "building websites,design,coding", "Any degree / Diploma / BCA",
  "HTML, CSS and JavaScript; React; Backend with Node.js",
  "HTML and CSS > JavaScript > React > Backend > Host a full-stack project"),
 "Cybersecurity Analyst": ("networking,linux,network security,cryptography,ethical hacking,firewalls,python,risk assessment",
  "security,investigation,protecting systems", "B.Tech / BCA / B.Sc IT",
  "Computer Networks; Security Fundamentals; Ethical Hacking",
  "Networking and Linux > Security basics > Practice labs > Entry-level certification"),
 "Cloud Engineer": ("linux,networking,aws,azure,docker,kubernetes,devops,python",
  "infrastructure,automation,servers", "B.Tech / BCA / MCA",
  "Linux Administration; AWS or Azure Fundamentals; Docker and Kubernetes",
  "Linux and networking > One cloud platform > Containers > CI/CD project"),
 "UI/UX Designer": ("figma,wireframing,prototyping,user research,visual design,html,css,responsive design",
  "design,creativity,understanding users", "Any degree / Design diploma",
  "Design Principles; Figma; User Research Methods",
  "Design basics > Figma > Wireframes and prototypes > 3 case studies"),
}

# Hand-written sample profiles with the expected career, used to check relevance
TESTS = [
 ("java,oop,data structures,coding", "Software Developer"),
 ("c++,algorithms,git,problem solving", "Software Developer"),
 ("excel,power bi,reporting", "Data Analyst"),
 ("sql,tableau,business insights", "Data Analyst"),
 ("statistics,probability,machine learning,prediction", "Data Scientist"),
 ("pandas,statistics,research,mathematics", "Data Scientist"),
 ("deep learning,pytorch,artificial intelligence", "Machine Learning Engineer"),
 ("tensorflow,python,docker,automation", "Machine Learning Engineer"),
 ("html,javascript,react", "Web Developer"),
 ("node.js,css,building websites", "Web Developer"),
 ("linux,ethical hacking,security", "Cybersecurity Analyst"),
 ("networking,cryptography,firewalls", "Cybersecurity Analyst"),
 ("aws,kubernetes,devops", "Cloud Engineer"),
 ("azure,linux,servers", "Cloud Engineer"),
 ("figma,user research,creativity", "UI/UX Designer"),
 ("wireframing,prototyping,design", "UI/UX Designer"),
]

def split(text):
    return [t.strip().lower() for t in text.split(",") if t.strip()]

NAMES = list(CAREERS)
vectorizer = TfidfVectorizer(analyzer=split)
matrix = vectorizer.fit_transform([f"{c[0]},{c[1]}" for c in CAREERS.values()])
SKILLS = sorted({s for c in CAREERS.values() for s in split(c[0])})
INTERESTS = sorted({s for c in CAREERS.values() for s in split(c[1])})

def recommend(profile):
    """Score = 60% TF-IDF cosine similarity + 40% share of required skills held."""
    have = set(split(profile))
    sims = cosine_similarity(vectorizer.transform([profile]), matrix)[0]
    rows = []
    for name, sim in zip(NAMES, sims):
        need = split(CAREERS[name][0])
        coverage = len(have & set(need)) / len(need)
        rows.append({"Career": name, "Match %": round(100 * (0.6 * sim + 0.4 * coverage), 1),
                     "Have": [s for s in need if s in have],
                     "Missing": [s for s in need if s not in have]})
    return sorted(rows, key=lambda r: r["Match %"], reverse=True)

def evaluate():
    ranked = [[r["Career"] for r in recommend(p)] for p, _ in TESTS]
    truth = [t for _, t in TESTS]
    pred = [r[0] for r in ranked]
    top1 = sum(a == b for a, b in zip(truth, pred)) / len(truth)
    top3 = sum(t in r[:3] for t, r in zip(truth, ranked)) / len(truth)
    p, r, f, _ = precision_recall_fscore_support(truth, pred, average="macro", zero_division=0)
    return {"Top-1 accuracy": top1, "Top-3 accuracy": top3,
            "Precision (macro)": p, "Recall (macro)": r, "F1-score (macro)": f}