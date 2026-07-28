import os
import json
import re

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data')
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/dataset')

os.makedirs(OUTPUT_DIR, exist_ok=True)

def convert_md_to_json(md_path):
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()

    filename = os.path.basename(md_path)
    name = os.path.splitext(filename)[0]

    sections = []
    lines = content.split('\n')
    current_section = {"title": "Pendahuluan", "content": []}
    section_num = 0

    for line in lines:
        header_match = re.match(r'^#{1,4}\s+(.+)$', line)
        if header_match:
            if current_section["content"]:
                current_section["content"] = '\n'.join(current_section["content"]).strip()
                if current_section["content"]:
                    sections.append(current_section)
            section_num += 1
            current_section = {"title": header_match.group(1).strip(), "content": []}
        else:
            current_section["content"].append(line)

    if current_section["content"]:
        current_section["content"] = '\n'.join(current_section["content"]).strip()
        if current_section["content"]:
            sections.append(current_section)

    data = {
        "filename": filename,
        "name": name,
        "total_sections": len(sections),
        "total_chars": len(content),
        "sections": sections
    }

    json_path = os.path.join(OUTPUT_DIR, f"{name}.json")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"✅ Converted {filename} -> {name}.json ({len(sections)} sections, {len(content)} chars)")
    return data

def main():
    md_files = [f for f in os.listdir(DATA_DIR) if f.endswith('.md') and f != 'apialquran.md']
    
    if not md_files:
        print("No .md files found in /data directory")
        return

    all_data = {}
    total_chars = 0

    for md_file in md_files:
        md_path = os.path.join(DATA_DIR, md_file)
        data = convert_md_to_json(md_path)
        all_data[data["name"]] = data
        total_chars += data["total_chars"]

    # Create index file
    index = []
    for name, data in all_data.items():
        index.append({
            "name": name,
            "filename": data["filename"],
            "total_sections": data["total_sections"],
            "total_chars": data["total_chars"]
        })

    index_path = os.path.join(OUTPUT_DIR, "_index.json")
    with open(index_path, 'w', encoding='utf-8') as f:
        json.dump(index, f, indent=2, ensure_ascii=False)

    print(f"\n📊 Total: {len(md_files)} files converted, {total_chars} total characters")
    print(f"📁 Output: {OUTPUT_DIR}/")

if __name__ == "__main__":
    main()
