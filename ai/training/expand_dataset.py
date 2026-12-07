
import os
import pandas as pd

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

DATASET_PATH = os.path.join(
    BASE_DIR, "ai", "datasets", "complaints_dataset.csv"
)

OUTPUT_PATH = os.path.join(
    BASE_DIR, "ai", "datasets", "complaints_dataset_expanded.csv"
)

# Load original dataset
original_df = pd.read_csv(DATASET_PATH)

required_columns = {"text", "category", "priority"}

if not required_columns.issubset(original_df.columns):
    raise ValueError("Dataset columns are incorrect!")

original_df = original_df.dropna(
    subset=["text", "category", "priority"]
).copy()

original_df["text"] = original_df["text"].astype(str).str.strip()

# Category-specific synthetic examples
data = {

    "Electricity": [
        ("There is no electricity in my room", "High"),
        ("The power supply in my hostel room has stopped", "High"),
        ("My room light is not working", "Medium"),
        ("The ceiling fan is not starting", "Medium"),
        ("The electrical switchboard is not working", "Medium"),
        ("There is a power failure in our hostel block", "High"),
        ("The corridor lights are not working", "Low"),
        ("My charging socket has stopped working", "Low"),
        ("Repeated electricity cuts are happening", "High"),
        ("No power is available in the study room", "Medium"),
        ("Room mein bijli nahi aa rahi hai", "High"),
        ("Mere room ka switchboard kaam nahi kar raha", "Medium"),
        ("Hostel ke fan mein power nahi aa rahi", "Medium"),
        ("Poore floor ki electricity band hai", "High"),
        ("Room ki tube light kharab hai", "Low"),
        ("Charging point se electricity nahi aa rahi", "Low"),
    ],

    "Plumbing": [
        ("The bathroom pipe is leaking", "Medium"),
        ("The washbasin pipe is broken", "Medium"),
        ("The toilet tap is damaged", "Medium"),
        ("The bathroom drain is blocked", "High"),
        ("The main water pipeline has a leakage", "High"),
        ("Water is leaking from the pipe joint", "Medium"),
        ("The washbasin tap is loose", "Low"),
        ("The bathroom shower is not working", "Medium"),
        ("The toilet flush is not working", "High"),
        ("The kitchen sink pipe is leaking", "Medium"),
        ("Bathroom ki pipe leak ho rahi hai", "Medium"),
        ("Washbasin ka tap toot gaya hai", "Low"),
        ("Bathroom ka drain jam ho gaya hai", "High"),
        ("Toilet flush kharab hai", "High"),
        ("Pipe ke joint se paani leak ho raha hai", "Medium"),
        ("Bathroom shower se paani nahi nikal raha", "Medium"),
    ],

    "Water Supply": [
        ("There is no water supply in the hostel", "High"),
        ("Water supply has stopped in our block", "High"),
        ("There is no drinking water available", "High"),
        ("The bathroom has no water supply", "High"),
        ("The hostel water tank is almost empty", "Medium"),
        ("Water supply is irregular in my room", "Medium"),
        ("The water cooler has no drinking water", "Medium"),
        ("There is very low water pressure in the hostel", "Medium"),
        ("Water has not been available since morning", "High"),
        ("The hostel taps are dry", "High"),
        ("Hostel mein paani nahi aa raha hai", "High"),
        ("Subah se drinking water nahi mil raha", "High"),
        ("Bathroom mein paani bahut kam aa raha hai", "Medium"),
        ("Block mein water supply band hai", "High"),
        ("Hostel ki tanki mein paani nahi hai", "High"),
        ("Room mein paani ki supply irregular hai", "Medium"),
    ],

    "Room Cleaning": [
        ("My hostel room has not been cleaned", "Low"),
        ("The bathroom is dirty and needs cleaning", "Medium"),
        ("The dustbins have not been emptied", "Medium"),
        ("The hostel corridor needs cleaning", "Low"),
        ("There is dust all over my room", "Low"),
        ("The washroom has not been cleaned properly", "Medium"),
        ("Cleaning staff has not visited our floor", "Medium"),
        ("The common area is dirty", "Low"),
        ("Garbage has not been collected", "Medium"),
        ("Please arrange room cleaning", "Low"),
        ("Mere room ki safai nahi hui hai", "Low"),
        ("Bathroom bahut ganda hai", "Medium"),
        ("Floor par kachra pada hua hai", "Low"),
        ("Dustbin kai din se empty nahi hua", "Medium"),
        ("Hostel corridor ki safai nahi hui", "Low"),
        ("Washroom cleaning ki zarurat hai", "Medium"),
    ],

    "Wi-Fi / Internet": [
        ("Hostel WiFi is not connecting", "Medium"),
        ("The internet speed is very slow", "Low"),
        ("WiFi keeps disconnecting", "Medium"),
        ("Internet is not working for online classes", "High"),
        ("The WiFi in block C is not working", "Medium"),
        ("The internet connection has stopped", "High"),
        ("My WiFi password is not working", "Low"),
        ("There is no network in my hostel room", "Medium"),
        ("Hostel internet disconnects frequently", "Medium"),
        ("There is no internet access since morning", "High"),
        ("Hostel ka WiFi connect nahi ho raha", "Medium"),
        ("Mere room mein internet nahi chal raha", "Medium"),
        ("WiFi baar baar disconnect ho raha hai", "Medium"),
        ("Online class ke liye internet nahi mil raha", "High"),
        ("Internet ki speed bahut slow hai", "Low"),
        ("Block ka WiFi band hai", "High"),
    ],

    "Other Maintenance": [
        ("The hostel door lock is broken", "Medium"),
        ("The window handle is damaged", "Low"),
        ("The staircase railing is loose", "High"),
        ("The room furniture needs repair", "Low"),
        ("The ceiling fan is making unusual noise", "Medium"),
        ("The common room furniture is damaged", "Low"),
        ("The hostel door is not closing properly", "Medium"),
        ("A broken chair needs replacement", "Low"),
        ("The room ceiling has a maintenance issue", "Medium"),
        ("The study table is damaged", "Low"),
        ("Room ka door lock kharab hai", "Medium"),
        ("Window ka handle toot gaya hai", "Low"),
        ("Hostel ki railing dheeli ho gayi hai", "High"),
        ("Study table repair karwani hai", "Low"),
        ("Ceiling fan se ajeeb awaaz aa rahi hai", "Medium"),
        ("Room ka furniture toot gaya hai", "Low"),
    ]
}

# Convert synthetic examples into DataFrame
new_rows = []

for category, examples in data.items():
    for complaint_text, priority in examples:
        new_rows.append({
            "text": complaint_text,
            "category": category,
            "priority": priority
        })

new_df = pd.DataFrame(new_rows)

# Combine original and synthetic records
combined_df = pd.concat(
    [original_df, new_df],
    ignore_index=True
)

# Normalize text only for duplicate detection
combined_df["normalized_text"] = (
    combined_df["text"]
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)

# Detect same complaint assigned to different categories
category_conflicts = (
    combined_df.groupby("normalized_text")["category"]
    .nunique()
)

conflicts = category_conflicts[category_conflicts > 1]

print("\n========== DATASET VALIDATION ==========")

print("Original records:", len(original_df))
print("New examples:", len(new_df))

# Remove duplicate complaint text
combined_df = combined_df.drop_duplicates(
    subset=["normalized_text"],
    keep="first"
).copy()

combined_df.drop(
    columns=["normalized_text"],
    inplace=True
)

combined_df.reset_index(drop=True, inplace=True)

print("Unique combined records:", len(combined_df))

print("\nCategory Distribution:")
print(combined_df["category"].value_counts())

print("\nPriority Distribution:")
print(combined_df["priority"].value_counts())

print("\nDuplicate complaint texts:",
      combined_df["text"].str.lower().str.strip().duplicated().sum())

print("\nCross-category conflicts detected before removal:", len(conflicts))

if len(conflicts) > 0:
    print("\nConflicting examples:")
    print(conflicts.index.tolist())

print("\nMissing Values:")
print(combined_df.isnull().sum())

print(
    "\nEmpty Complaint Text:",
    combined_df["text"].astype(str).str.strip().eq("").sum()
)

# Save expanded dataset separately
combined_df.to_csv(OUTPUT_PATH, index=False)

print("\nExpanded dataset saved successfully!")
print("Output:", OUTPUT_PATH)
print("Total records:", len(combined_df))
