import xml.etree.ElementTree as ET
import csv
import sys

xml_path = sys.argv[1]
output_path = sys.argv[2]
count = 0

with open(output_path, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.DictWriter(f, fieldnames=[
        "source_dataset", "source_record_id", "message_text",
        "language", "collection_method", "collection_time",
        "manual_label"
    ])
    writer.writeheader()

    for event, elem in ET.iterparse(xml_path, events=("end",)):
        if elem.tag == "message":
            profile = elem.find("messageProfile")
            collection = elem.find("collectionMethod")

            writer.writerow({
                "source_dataset": "NUS_SMS_Corpus_2015",
                "source_record_id": elem.get("id", ""),
                "message_text": elem.findtext("text", ""),
                "language": profile.get("language", "") if profile is not None else "",
                "collection_method": collection.get("method", "") if collection is not None else "",
                "collection_time": collection.get("time", "") if collection is not None else "",
                "manual_label": "pending"
            })
            count += 1
            elem.clear()

print("Extracted records:", count)
print("Output:", output_path)
