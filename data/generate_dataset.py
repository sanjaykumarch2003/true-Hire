"""
Generates a labeled dataset of job postings (real vs fake) for training.
Purely template + randomization based -- no internet/API calls needed.

NOTE FOR THE STUDENT: This synthetic dataset is enough to get a working
prototype running end-to-end. For your final submission, replace this with
a real public dataset for stronger, defensible accuracy numbers, e.g.:
  - "Real or Fake Job Posting Prediction" dataset on Kaggle (EMSCAD dataset)
Just make sure the CSV has two columns: text, label (0 = real, 1 = fake),
then re-run ml/train_model.py -- nothing else needs to change.
"""
import csv
import random

random.seed(42)

real_titles = [
    "Software Engineer", "Data Analyst", "Backend Developer", "Product Manager",
    "UX Designer", "DevOps Engineer", "QA Engineer", "Marketing Executive",
    "HR Coordinator", "Business Analyst", "Sales Executive", "Full Stack Developer",
    "Machine Learning Engineer", "Content Writer", "Accountant", "Operations Manager",
]
real_companies = [
    "Infosys", "TCS", "Wipro", "Accenture", "Cognizant", "HCL Technologies",
    "Tech Mahindra", "Capgemini", "Zoho", "Freshworks", "Razorpay", "Flipkart",
]
real_locations = ["Bangalore", "Hyderabad", "Pune", "Chennai", "Gurgaon", "Mumbai", "Remote"]
real_templates = [
    "We are hiring a {title} to join our team at {company}, {location}. "
    "The ideal candidate has {exp} years of experience and a degree in a relevant field. "
    "Responsibilities include collaborating with cross-functional teams, writing clean "
    "documented code, and participating in code reviews. We offer a competitive salary, "
    "health insurance, and standard company benefits. Interested candidates should submit "
    "their resume through our official careers portal.",

    "{company} is looking for a {title} for our {location} office. Requirements: "
    "{exp}+ years of relevant experience, strong communication skills, and a bachelor's "
    "degree. This is a full-time, on-site/remote-friendly role with standard working hours. "
    "Selected candidates will go through a structured interview process including a "
    "technical round and an HR round. Compensation is as per industry standards.",

    "Join {company} as a {title}! Location: {location}. We value collaboration, "
    "continuous learning, and ownership. You'll work with a small team to ship "
    "features end-to-end. Minimum qualification: bachelor's degree, {exp} years "
    "of experience preferred. Apply via LinkedIn or our company website with your "
    "updated resume and portfolio.",
]

fake_templates = [
    "URGENT HIRING!!! Work from home and earn Rs.50,000 per week with NO EXPERIENCE "
    "needed! Just pay a small registration fee of Rs.999 to get your starter kit and "
    "begin immediately. Limited slots available, apply now before it's too late! "
    "Contact us on WhatsApp only, no email required.",

    "Congratulations! You have been shortlisted for a {title} position with guaranteed "
    "income of Rs.80,000/month. No interview needed, no resume needed. Just send your "
    "bank account details and Aadhar number to confirm your seat. Processing fee of "
    "Rs.1500 required before we can release your offer letter.",

    "Part time job, work only 2 hours a day, earn unlimited income doing simple data "
    "entry / typing work. 100% guaranteed job, no qualification required, no age limit. "
    "Send Rs.500 as security deposit to get login access to our earning portal today "
    "only! Hurry, offer ends tonight.",

    "We are pleased to inform you that you are SELECTED for {title} role at a top MNC. "
    "Kindly deposit Rs.2000 as a refundable document verification fee to our company "
    "account within 24 hours to confirm your joining, failing which the offer will be "
    "given to the next candidate. Reply immediately with your bank details.",

    "EARN FROM HOME!!! No boss, no fixed hours, no experience, no degree required. "
    "Just forward this message to 10 friends and pay a one-time membership fee to "
    "unlock unlimited earning potential. Payment only accepted via UPI or Paytm, no "
    "company registration or GST details available on request.",
]

rows = []

for _ in range(220):
    t = random.choice(real_templates)
    text = t.format(
        title=random.choice(real_titles),
        company=random.choice(real_companies),
        location=random.choice(real_locations),
        exp=random.choice([0, 1, 2, 3, 5]),
    )
    rows.append((text, 0))

for _ in range(220):
    t = random.choice(fake_templates)
    text = t.format(title=random.choice(real_titles))
    rows.append((text, 1))

random.shuffle(rows)

with open("data/job_postings.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["text", "label"])
    writer.writerows(rows)

print(f"Generated {len(rows)} rows -> data/job_postings.csv")
