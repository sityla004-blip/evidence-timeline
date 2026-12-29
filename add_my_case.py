import os
import sys
import cases

folder = sys.argv[1]
name = sys.argv[2]

cases.init_db()
case_id = cases.create_case(name, f"Evidence from {folder}")
for filename in sorted(os.listdir(folder)):
    count = cases.add_evidence(case_id, os.path.join(folder, filename))
    if count is not None:
        print(f"Added {filename}: {count} events")
cases.analyze_case(case_id)
print(f"Case {case_id} created with {len(cases.get_timeline(case_id)[1])} flag(s).")
