"""
ScamGuard CLI Interface
Command-line application for scam detection
"""

from detector import detect, detect_batch

def main():
    print("ScamGuard - AI Scam Detection System")
    print("=" * 50)
    
    while True:
        print("\nOptions:")
        print("1. Single Message Detection")
        print("2. Batch Message Detection")
        print("3. Exit")
        
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice == "1":
            single_detection()
        elif choice == "2":
            batch_detection()
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Please try again.")

def single_detection():
    print("\nSingle Message Detection")
    print("-" * 30)
    
    message = input("Enter message: ").strip()
    
    if not message:
        print("No message entered!")
        return
    
    print("Analyzing message...")
    result = detect(message)
    
    print(f"\nResult: {result['label']}")
    print(f"Confidence: {result['confidence']*100:.1f}%")
    print(f"Type: {result['scam_type']}")
    print(f"Reason: {result['reason']}")
    
    if result['label'] == 'Scam':
        print("\nWarning: Potential scam detected!")

def batch_detection():
    print("\nBatch Message Detection")
    print("-" * 30)
    print("Enter messages (one per line). Type 'DONE' on a new line to finish:")
    
    messages = []
    while True:
        line = input().strip()
        if line.upper() == 'DONE':
            break
        if line:
            messages.append(line)
    
    if not messages:
        print("No messages entered!")
        return
    
    print(f"Analyzing {len(messages)} messages...")
    results = detect_batch(messages)
    
    scam_count = sum(1 for r in results if r["label"] == "Scam")
    safe_count = len(messages) - scam_count
    
    print(f"\nBatch Results:")
    print(f"Total Messages: {len(messages)}")
    print(f"Scams Detected: {scam_count}")
    print(f"Safe Messages: {safe_count}")
    print(f"Scam Detection Rate: {(scam_count/len(messages))*100:.1f}%")
    
    scam_messages = [(msg, result) for msg, result in zip(messages, results) if result['label'] == 'Scam']
    
    if scam_messages:
        print(f"\nScam Messages Found ({len(scam_messages)}):")
        for i, (msg, result) in enumerate(scam_messages, 1):
            print(f"\n{i}. {msg[:60]}...")
            print(f"   Type: {result['scam_type']}")
            print(f"   Confidence: {result['confidence']*100:.1f}%")
            print(f"   Reason: {result['reason']}")

if __name__ == "__main__":
    main()