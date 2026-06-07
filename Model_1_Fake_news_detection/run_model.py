from transformers import XLMRobertaTokenizer, XLMRobertaForSequenceClassification
import torch

# ===============================
# SET YOUR MODEL PATH
# ===============================
model_path = r"C:\Users\anura\OneDrive\Desktop\MY_FOLDER\Semester-6\MINI_project\fake_news_model_backup_final"

# ===============================
# LOAD MODEL + TOKENIZER
# ===============================
tokenizer = XLMRobertaTokenizer.from_pretrained(model_path)
model = XLMRobertaForSequenceClassification.from_pretrained(model_path)

# ===============================
# DEVICE SETUP
# ===============================
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model.to(device)

print("Using device:", device)

# ===============================
# PREDICT FUNCTION
# ===============================
def predict(text):
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=512
    )

    inputs = {k: v.to(device) for k, v in inputs.items()}

    with torch.no_grad():
        outputs = model(**inputs)

    probs = torch.softmax(outputs.logits, dim=1)
    label_id = torch.argmax(probs).item()
    prob = probs[0][label_id].item()

    label = "Fake News" if label_id == 1 else "Real News"
    return label, prob

# ===============================
# RUN LOOP
# ===============================
while True:
    text = input("\nEnter news (type 'exit' to stop): ")

    if text.lower() == "exit":
        break

    label, prob = predict(text)
    print(f"\nPrediction: {label}")
    print(f"Confidence: {prob:.4f}")