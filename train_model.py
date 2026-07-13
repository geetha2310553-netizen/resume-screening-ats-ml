import os
import zipfile
import glob
import re
import joblib

from pdfminer.high_level import extract_text
import docx

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


# --------------------------------
# CLEAN TEXT
# --------------------------------

def clean_text(text):

    text = text.lower()
    text = re.sub(r'\d+', ' ', text)
    text = re.sub(r'\W+', ' ', text)

    return text


# --------------------------------
# EXTRACT TEXT FROM RESUME
# --------------------------------

def extract_resume_text(file_path):

    text = ""

    if file_path.endswith(".pdf"):

        try:
            text = extract_text(file_path)
        except:
            pass

    elif file_path.endswith(".docx"):

        try:
            doc = docx.Document(file_path)
            text = " ".join([p.text for p in doc.paragraphs])
        except:
            pass

    elif file_path.endswith(".txt"):

        try:
            with open(file_path, "r", errors="ignore") as f:
                text = f.read()
        except:
            pass

    return text


# --------------------------------
# STEP 1: EXTRACT DATASET ZIP
# --------------------------------

print("Extracting dataset...")

with zipfile.ZipFile("folder.zip", "r") as z:
    z.extractall("dataset")


# --------------------------------
# STEP 2: EXTRACT CATEGORY ZIP FILES
# --------------------------------

print("Extracting category folders...")

for zfile in glob.glob("dataset/*.zip"):

    category = os.path.basename(zfile).replace(".zip", "")

    with zipfile.ZipFile(zfile, "r") as z:

        z.extractall("dataset_extracted/" + category)


# --------------------------------
# STEP 3: BUILD TRAINING DATA
# --------------------------------

texts = []
labels = []

print("Reading resumes...")

for category in os.listdir("dataset_extracted"):

    folder = os.path.join("dataset_extracted", category)

    for file in os.listdir(folder):

        path = os.path.join(folder, file)

        text = extract_resume_text(path)

        if text.strip():

            texts.append(clean_text(text))
            labels.append(category.upper())


print("Total resumes loaded:", len(texts))


# --------------------------------
# STEP 4: TF-IDF VECTOR
# --------------------------------

vectorizer = TfidfVectorizer(
    stop_words="english",
    max_features=5000,
    ngram_range=(1, 2)
)

X = vectorizer.fit_transform(texts)


# --------------------------------
# STEP 5: TRAIN MODEL
# --------------------------------

print("Training ML model...")

model = LogisticRegression(max_iter=1000)

model.fit(X, labels)


# --------------------------------
# STEP 6: SAVE MODEL
# --------------------------------

joblib.dump(model, "resume_model.pkl")
joblib.dump(vectorizer, "vectorizer.pkl")

print("Model training completed!")

print("Saved files:")
print("resume_model.pkl")
print("vectorizer.pkl")