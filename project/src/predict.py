import json
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import requests
from io import BytesIO

# 1. ლოკალური ფაილების მისამართები (PyCharm-ის პროექტის მიხედვით)
MODEL_PATH = "models/mushroom_detector_v1.pth"
CLASS_INDEX_PATH = "models/class_indices.json"

# 2. კლასების სახელების ჩატვირთვა
with open(CLASS_INDEX_PATH, "r", encoding="utf-8") as f:
    idx_to_class = json.load(f)
num_classes = len(idx_to_class)

# 3. მოდელის სტრუქტურის აწყობა (GPU-ს ავტომატური ამოცნობით, თუ გაქვს)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print(f"მოდელი ეშვება {device}-ზე...")

model = models.mobilenet_v2(weights=None)
in_features = model.classifier[1].in_features
model.classifier = nn.Sequential(
    nn.Dropout(p=0.2),
    nn.Linear(in_features, num_classes),
)

# 4. შენი ნასწავლი წონების ჩატვირთვა
model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
model = model.to(device)
model.eval()

# 5. ფოტოს ტრანსფორმაცია
transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
])


# 6. წინასწარმეტყველების ფუნქცია
def predict_image(image_path_or_url):
    print(f"ფოტოს დამუშავება: {image_path_or_url}")
    try:
        if image_path_or_url.startswith("http"):
            response = requests.get(image_path_or_url)
            img = Image.open(BytesIO(response.content)).convert("RGB")
        else:
            img = Image.open(image_path_or_url).convert("RGB")
    except Exception as e:
        print(f"❌ ფოტოს გახსნის შეცდომა: {e}")
        return

    img_t = transform(img).unsqueeze(0).to(device)

    with torch.no_grad():
        outputs = model(img_t)
        probabilities = torch.nn.functional.softmax(outputs[0], dim=0)

    top_prob, top_catid = torch.max(probabilities, 0)
    predicted_class = idx_to_class[str(top_catid.item())]

    print("-" * 40)
    print(f"🍄 ამოცნობილი სოკო: {predicted_class}")
    print(f"📊 დარწმუნებულია:  {top_prob.item() * 100:.2f}%-ით")
    print("-" * 40)


if __name__ == "__main__":
    # აქ ჩაწერე შენი სურათის ზუსტი სახელი (ბრჭყალებში)
    my_image = "../tyuili_werewo.jpg"

    # ფუნქციის გაშვება შენს სურათზე
    predict_image(my_image)

    # ტესტი 2: კომპიუტერიდან
    # თუ რაიმე ფოტოს ჩააგდებ შენს პროექტში (მაგ. test_mushroom.jpg),
    # უბრალოდ მოხსენი # ნიშანი ქვედა ხაზს:
    # predict_image("test_mushroom.jpg")