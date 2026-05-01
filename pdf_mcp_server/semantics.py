from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import re
import sys
import os

sys.stdout.reconfigure(encoding='utf-8')


model = SentenceTransformer("all-mpnet-base-v2")

subject_code = sys.argv[1] if len(sys.argv) > 1 else input("Enter subject code for semantics (e.g. 3160714): ").strip()
if not subject_code:
    print("Subject code is required.")
    sys.exit(1)

with open(f"pdf_mcp_server/normalized_questions/{subject_code}_normalized_questions.txt", "r", encoding="utf-8") as f:
    questions = f.read()


questions = re.split(r"\n", questions)

# Let's remove any empty strings from the list so the Transformer doesn't crash later!
questions = [q for q in questions if q.strip()]

for i in range(len(questions)):
    # Your regex here is absolutely perfect! It strips the number and the period.
    questions[i] = re.sub(r"^\d+\.\s*", "", questions[i])

print(f"Successfully loaded {len(questions)} clean questions!")

embeddings = model.encode(questions)

similarity_matrix = cosine_similarity(embeddings)

threshold = 0.89
merged_groups = []
visited = set()

for i in range(len(questions)):
    if i in visited:
        continue
    group = [questions[i]]
    visited.add(i)
    for j in range(i+1, len(questions)):
        if similarity_matrix[i][j] > threshold:
            group.append(questions[j])
            visited.add(j)
    merged_groups.append(group)

output_dir = "pdf_mcp_server/grouped_questions"
os.makedirs(output_dir, exist_ok=True)
with open(f"{output_dir}/{subject_code}_grouped_questions.txt", "w", encoding="utf-8") as f:
    for group in merged_groups:
        f.write(f"{group}\n")