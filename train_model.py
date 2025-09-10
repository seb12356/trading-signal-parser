import json
from datasets import Dataset
from transformers import T5Tokenizer,T5ForConditionalGeneration,TrainingArguments,Trainer,EarlyStoppingCallback
import torch
from parser import prepare_training_example


def load_and_process_data(data_file):
    #load synthetic data and convert to training format
    with open(data_file, "r") as f:
        data = json.load(f)

    processed_data = []
    for item in data:
        if item.get("raw") and item.get("symbol"):
            try:
                processed_example = prepare_training_example(item)
                processed_data.append(processed_example)
            except Exception as e:
                print(f"Failed to process example: {e}")
                continue

    return processed_data


def tokenize_examples(examples, tokenizer):
    #tokenize input and target text for T5
    model_input = tokenizer(
        examples["input_text"],
        max_length=256,
        padding="max_length",
        truncation=True )

    with tokenizer.as_target_tokenizer():
        labels = tokenizer(
            examples["target_text"],
            max_length=256,
            padding="max_length",
            truncation=True)

    model_input["labels"] = labels["input_ids"]
    return model_input


def main():
    print("CUDA available:", torch.cuda.is_available())
    print("Device:", torch.device("cuda" if torch.cuda.is_available() else "cpu"))

    # load and process data
    processed_data = load_and_process_data("synthetic_signals.json")
    print(f"Processed {len(processed_data)} examples")

    dataset = Dataset.from_list(processed_data)
    train_test = dataset.train_test_split(test_size=0.1)

    # setup model and tokenizer
    tokenizer = T5Tokenizer.from_pretrained("t5-base")
    model = T5ForConditionalGeneration.from_pretrained("t5-base")

    # tokenize datasets
    tokenized = train_test.map(lambda x: tokenize_examples(x, tokenizer), batched=False)

    # training config
    training_args = TrainingArguments(
        output_dir="./checkpoints",
        per_device_train_batch_size=2,
        per_device_eval_batch_size=2,
        num_train_epochs=1,
        logging_steps=40,
        save_steps=5000,
        eval_steps=100,
        save_total_limit=2,
        fp16=True,
        learning_rate=3e-4,
        load_best_model_at_end=True,
        metric_for_best_model="eval_loss",
        greater_is_better=False,)

    # Train
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized["test"],
        tokenizer=tokenizer,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=3)])

    trainer.train()

    # Save model
    model.save_pretrained("trained_model")
    tokenizer.save_pretrained("trained_model")


if __name__ == "__main__":
    main()
