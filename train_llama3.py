import torch
from datasets import load_dataset
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    TrainingArguments,
    pipeline
)
from peft import LoraConfig, get_peft_model
from trl import SFTTrainer
import os

def train_llama3():
    print("🔥 Starting Llama 3 Fine-Tuning...")
    
    model_id = "meta-llama/Llama-3.1-8B-Instruct"
    dataset_name = "train_llama3.jsonl"
    
    # 1. Load Dataset
    dataset = load_dataset("json", data_files=dataset_name, split="train")
    
    # 2. Load Tokenizer
    tokenizer = AutoTokenizer.from_pretrained(model_id, token=True)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    
    # 3. Load Model
    # On Mac, we can't use bitsandbytes (4-bit), so we use float16 or bfloat16
    device = "mps" if torch.backends.mps.is_available() else "cpu"
    print(f"Using device: {device}")
    
    model = AutoModelForCausalLM.from_pretrained(
        model_id,
        torch_dtype=torch.float16,
        device_map=device,
        token=True
    )
    
    # 4. LoRA Configuration
    peft_config = LoraConfig(
        r=16,
        lora_alpha=32,
        target_modules=["q_proj", "v_proj", "k_proj", "o_proj"],
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
    )
    
    # 5. Training Arguments
    training_args = TrainingArguments(
        output_dir="./llama3_toyota_results",
        num_train_epochs=3,
        per_device_train_batch_size=1, # Small batch size for Mac memory
        gradient_accumulation_steps=4,
        learning_rate=2e-4,
        weight_decay=0.01,
        logging_steps=10,
        save_steps=100,
        fp16=False, # Mac uses MPS, not CUDA fp16
        bf16=False,
        max_grad_norm=0.3,
        warmup_ratio=0.03,
        lr_scheduler_type="constant",
        report_to="none"
    )
    
    # 6. Trainer
    trainer = SFTTrainer(
        model=model,
        train_dataset=dataset,
        peft_config=peft_config,
        dataset_text_field="text", # We need to format the dataset first
        max_seq_length=512,
        tokenizer=tokenizer,
        args=training_args,
        packing=False,
    )
    
    # Formatting function for SFTTrainer
    def formatting_prompts_func(example):
        output_texts = []
        for i in range(len(example['instruction'])):
            text = f"<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\n{example['instruction'][i]}<|eot_id|><|start_header_id|>user<|end_header_id|>\n\n{example['input'][i]}<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n{example['output'][i]}<|eot_id|>"
            output_texts.append(text)
        return output_texts

    trainer.formatting_func = formatting_prompts_func
    
    # 7. Train
    print("🚀 Training started...")
    trainer.train()
    
    # 8. Save Model
    trainer.model.save_pretrained("./llama3_toyota_final")
    tokenizer.save_pretrained("./llama3_toyota_final")
    print("✅ Fine-tuning complete! Model saved to ./llama3_toyota_final")

if __name__ == "__main__":
    train_llama3()
