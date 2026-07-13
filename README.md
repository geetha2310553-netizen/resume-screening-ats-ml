# Resume Screening ATS using Machine Learning

Applicant Tracking System (ATS) built with **Python**, **Streamlit**, and **Machine Learning** to automate resume screening. The application extracts text from resumes, predicts the candidate's job category, calculates an ATS compatibility score, and compares resumes with a job description using similarity matching.

---

## Features

- Upload resumes in **PDF**, **DOCX**, or **TXT** format
- Automatic resume text extraction
- Resume preprocessing and cleaning
- Machine Learning-based resume classification
- ATS score calculation
- Job Description (JD) matching using TF-IDF and Cosine Similarity
- Interactive dashboard with Streamlit
- Visual analytics and candidate insights

---

## Technologies Used

- Python
- Streamlit
- Scikit-learn
- Pandas
- NumPy
- Plotly
- PDFMiner
- python-docx
- Joblib

---

## Machine Learning

- Text preprocessing
- TF-IDF Vectorization
- Logistic Regression Classifier
- Cosine Similarity for Job Description Matching

---

## Project Structure

```
ATS/
│── data/
│── dataset/
│── dataset_extracted/
│── resume_model.pkl
│── vectorizer.pkl
│── train_model.py
│── new.py
│── requirements.txt
│── README.md
```

---

## Installation

### Clone the repository

```bash
git clone https://github.com/your-username/resume-screening-ats-ml.git
cd resume-screening-ats-ml
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Train the model (optional)

```bash
python train_model.py
```

### Run the application

```bash
streamlit run new.py
```

---

## How It Works

1. Upload one or more resumes.
2. Enter the Job Description (optional).
3. Resume text is extracted automatically.
4. Text is cleaned and transformed using TF-IDF.
5. The ML model predicts the resume category.
6. ATS score and JD similarity score are generated.
7. Results are displayed in an interactive dashboard.

---

## Future Improvements

- Resume ranking system
- Skill gap analysis
- Keyword recommendations
- Support for more document formats
- Deep Learning-based resume classification
- Recruiter login and candidate database

---

## Author

**Geetha V P**

B.E. Electronics and Communication Engineering  
SSN College of Engineering

---

## License

This project is developed for educational and learning purposes.
