"""
ScamGuard Model Evaluation
Evaluate detection performance on datasets
"""

import pandas as pd
from tqdm import tqdm
import argparse
from detector import detect, detect_batch

def calculate_metrics(actual_labels, predicted_labels):
    """Calculate accuracy, recall, and F1-score"""
    total = len(actual_labels)
    if total == 0:
        return {"total": 0, "correct": 0, "accuracy": 0.0, "class_metrics": {}}

    # Clean labels
    actual_clean = [str(label).lower().strip() for label in actual_labels]
    predicted_clean = [str(label).lower().strip() for label in predicted_labels]
    
    # Calculate overall accuracy
    correct = sum(1 for a, p in zip(actual_clean, predicted_clean) if a == p)
    accuracy = (correct / total) * 100
    
    # Calculate metrics for each class
    class_metrics = {}
    unique_labels = set(actual_clean)
    
    for label in unique_labels:
        true_positives = 0
        false_negatives = 0
        false_positives = 0
        
        for actual, pred in zip(actual_clean, predicted_clean):
            if actual == label and pred == label:
                true_positives += 1
            elif actual == label and pred != label:
                false_negatives += 1
            elif actual != label and pred == label:
                false_positives += 1
        
        # Calculate metrics
        if true_positives + false_negatives > 0:
            recall = (true_positives / (true_positives + false_negatives)) * 100
        else:
            recall = 0
            
        if true_positives + false_positives > 0:
            precision = (true_positives / (true_positives + false_positives)) * 100
        else:
            precision = 0
            
        if precision + recall > 0:
            f1_score = (2 * precision * recall) / (precision + recall)
        else:
            f1_score = 0
        
        class_metrics[label] = {
            "recall": round(recall, 2),
            "precision": round(precision, 2),
            "f1_score": round(f1_score, 2)
        }
    
    return {
        "total": total,
        "correct": correct,
        "accuracy": round(accuracy, 2),
        "class_metrics": class_metrics
    }

def evaluate_model(dataset_path, limit=None, batch_size=10):
    """Evaluate model on dataset"""
    try:
        df = pd.read_csv(dataset_path)
        print(f"Loaded dataset with {len(df)} rows")
        print(f"Columns: {df.columns.tolist()}")
    except FileNotFoundError:
        print(f"Error: Dataset file not found at {dataset_path}")
        return

    if limit:
        df = df.head(limit)
        print(f"Limiting evaluation to first {limit} messages.")
    
    # Find text column
    text_col = None
    for col in ["message_text", "text", "message"]:
        if col in df.columns:
            text_col = col
            break
    
    if not text_col:
        print("Error: Could not find message text column")
        print(f"Available columns: {df.columns.tolist()}")
        return
    
    messages = df[text_col].astype(str).tolist()
    actual_labels = df['label'].astype(str).tolist()
    
    print(f"Evaluating {len(messages)} messages...")
    print(f"Text column: {text_col}")
    print(f"Sample message: {messages[0][:50]}...")

    # Process messages in batches
    predicted_labels = []
    
    for i in tqdm(range(0, len(messages), batch_size)):
        batch_messages = messages[i:i + batch_size]
        
        try:
            batch_results = detect_batch(batch_messages)
            batch_predicted = [result.get("label", "Uncertain") for result in batch_results]
            predicted_labels.extend(batch_predicted)
        except Exception as e:
            print(f"Error processing batch: {e}")
            predicted_labels.extend(["Uncertain"] * len(batch_messages))

    # Calculate metrics
    metrics = calculate_metrics(actual_labels, predicted_labels)
    
    print("\n" + "="*50)
    print("EVALUATION RESULTS")
    print("="*50)
    print(f"Total Messages: {metrics['total']}")
    print(f"Correct Predictions: {metrics['correct']}")
    print(f"Overall Accuracy: {metrics['accuracy']}%")
    print()
    
    print("PER-CLASS METRICS:")
    for label, class_metrics in metrics['class_metrics'].items():
        print(f"  {label.upper()}:")
        print(f"    Precision: {class_metrics['precision']}%")
        print(f"    Recall: {class_metrics['recall']}%")
        print(f"    F1-Score: {class_metrics['f1_score']}%")
        print()
    print("="*50)

def quick_test():
    """Run quick test with sample messages"""
    test_messages = [
        "Urgent! Your bank account will be blocked. Click here to verify.",
        "Your package has been shipped and will arrive tomorrow.",
        "Congratulations! You won $50,000. Click to claim your prize.",
        "Meeting scheduled for 2 PM tomorrow."
    ]
    
    print("Quick Test Results:")
    for i, message in enumerate(test_messages, 1):
        result = detect(message)
        print(f"{i}. {message[:40]}... -> {result['label']} ({result['confidence']*100:.1f}%)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate Scam Detection System")
    parser.add_argument("dataset", nargs="?", help="Path to dataset CSV file")
    parser.add_argument("--limit", type=int, help="Limit evaluation to first N messages")
    parser.add_argument("--batch-size", type=int, default=10, help="Batch size for processing")
    parser.add_argument("--quick-test", action="store_true", help="Run quick test")
    
    args = parser.parse_args()
    
    if args.quick_test:
        quick_test()
    elif args.dataset:
        evaluate_model(args.dataset, args.limit, args.batch_size)
    else:
        print("Please provide a dataset path or use --quick-test")
        print("Example: python evaluate.py scam_detection_dataset.csv --limit 100")