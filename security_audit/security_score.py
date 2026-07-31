import json

score = 100

penalties = {
    "CRITICAL": 20,
    "WARNING": 5
}

results = json.load(open("audit_results.json"))

for r in results:
    score -= penalties.get(r["status"], 0)

if score < 0:
    score = 0

print("\n=== SECURITY SCORE ===")
print(f"Score: {score}/100")

if score > 90:
    print("Excellent security posture")
elif score > 70:
    print("Good but improvements possible")
elif score > 50:
    print("Security needs improvement")
else:
    print("Security risk detected")