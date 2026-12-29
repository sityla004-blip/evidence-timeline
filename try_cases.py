import os
import sys
from cases import init_db, create_case, add_evidence, analyze_case, get_timeline

folder = sys.argv[1]

init_db()
case_id = create_case("Case 001: Demo", f"Evidence loaded from {folder}")

for filename in sorted(os.listdir(folder)):
    count = add_evidence(case_id, os.path.join(folder, filename))
    if count is not None:
        print(f"Added {filename}: {count} events")

analyze_case(case_id)
events, flags = get_timeline(case_id)

print()
for e in events:
    print(f"{e['timestamp']}  |  {e['source']}  |  {e['type']}  |  {e['details']}")
print()
for f in flags:
    print(f"FLAG: {f['source']}  |  {f['rule']}  |  {f['details']}")
