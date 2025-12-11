from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments, Trainer
from datasets import load_dataset
from peft import get_peft_model, LoraConfig, TaskType
import torch

# 选择基础模型（推荐使用参数小一点的模型开始）
base_model = "mistralai/Mistral-7B-v0.1"  # 或 meta-llama/Llama-2-7b-hf，如果你本地够大

tokenizer = AutoTokenizer.from_pretrained(base_model, trust_remote_code=True)
model = AutoModelForCausalLM.from_pretrained(base_model, torch_dtype=torch.float16, device_map="auto")

# 加载你的 CUAD 数据（转换成了 JSON 格式）
dataset = load_dataset("json", data_files={"train": "./cuad_lora_train.jsonl"}, split="train")


# 拼 prompt：Instruction + Input + Output
def format_example(example):
    return {
        "text": f"### 问题：{example['instruction']}\n\n{example['input']}\n\n### 回答：{example['output']}"
    }

dataset = dataset.map(format_example)

# Tokenize
def tokenize(example):
    return tokenizer(example["text"], truncation=True, padding="max_length", max_length=512)

dataset = dataset.map(tokenize)

# LoRA 配置
peft_config = LoraConfig(
    r=8,
    lora_alpha=32,
    target_modules=["q_proj", "v_proj"],
    lora_dropout=0.05,
    bias="none",
    task_type=TaskType.CAUSAL_LM
)

model = get_peft_model(model, peft_config)

# 训练参数
training_args = TrainingArguments(
    output_dir="./lora-cuad-output",
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4,
    num_train_epochs=3,
    learning_rate=2e-4,
    fp16=True,
    logging_steps=10,
    save_strategy="epoch"
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=dataset["train"]
)

trainer.train()
