import json

# 路径：请根据你的实际文件名修改
input_path = 'CUAD_v1.json'
output_path = 'cuad_lora_train.jsonl'

# 加载原始 CUAD 数据
with open(input_path, 'r', encoding='utf-8') as f:
    raw_data = json.load(f)

# 保存转换后的样本
with open(output_path, 'w', encoding='utf-8') as out_f:
    count = 0
    for ex in raw_data['data']:
        context = ex['paragraphs'][0]['context']
        for qa in ex['paragraphs'][0]['qas']:
            question = qa['question']
            answer = qa['answers'][0]['text'] if qa['answers'] else "无法确定"
            
            prompt = f"根据以下合同内容，回答：{question}\n\n{context}"
            response = answer.strip()

            out_f.write(json.dumps({"prompt": prompt, "response": response}, ensure_ascii=False) + '\n')

            count += 1
            if count >= 200:
                break
        if count >= 200:
            break

print(f"✅ 已保存 {count} 条微调样本到 {output_path}")
