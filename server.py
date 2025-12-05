import flwr as fl
import torch
from collections import OrderedDict
from typing import Dict, Optional, Tuple, List
from architecture import get_model
import json
import os

# --- Configuration ---
# UPGRADE: Increased rounds to 25 for deep convergence
NUM_ROUNDS = 25 
NUM_CLIENTS = 2 
DEVICE = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
METRICS_FILE = "fl_metrics.json"
MODEL_FILE = "global_model.pth"

# --- 1. Model Initialization ---
def get_initial_parameters() -> fl.common.Parameters:
    """Load the initial model state and convert to Flower format."""
    net = get_model()
    state_dict = net.state_dict()
    parameters = [val.cpu().numpy() for _, val in state_dict.items()]
    return fl.common.ndarrays_to_parameters(parameters)

# --- 2. Custom Evaluation/Aggregation Hook ---
def aggregate_metrics_fn(metrics: List[Tuple[int, Dict]]) -> Dict:
    """Aggregate Validation Acc, Test Acc, and F1 Scores."""
    total_examples = sum([num for num, _ in metrics])
    
    # Initialize counters for all metrics sent by client
    weighted_metrics = {
        "val_accuracy": 0.0,
        "test_accuracy": 0.0,
        "val_f1": 0.0,
        "test_f1": 0.0
    }
    
    # Aggregate weighted average
    for num_examples, m in metrics:
        for key in weighted_metrics:
            # Safely get the metric, default to 0.0 if missing
            weighted_metrics[key] += num_examples * m.get(key, 0.0)
            
    # Calculate final averages
    final_metrics = {k: v / total_examples for k, v in weighted_metrics.items()}
    
    # --- PRINT THE DETAILED REPORT TO TERMINAL ---
    print(f"\n[SERVER] Round Evaluation Report:")
    print(f"   ► Validation Accuracy: {final_metrics['val_accuracy']:.4f}")
    print(f"   ► Test Accuracy:       {final_metrics['test_accuracy']:.4f} (Generalization Check)")
    print(f"   ► Test F1 Score:       {final_metrics['test_f1']:.4f} (Reliability Check)")
    
    # Return the main 'accuracy' metric for history tracking compatibility 
    return {"accuracy": final_metrics['val_accuracy'], **final_metrics}

# --- 3. Start the Server ---
if __name__ == "__main__":
    
    # 3.1. Clean up old files
    if os.path.exists(METRICS_FILE):
        os.remove(METRICS_FILE)
    if os.path.exists(MODEL_FILE):
        os.remove(MODEL_FILE)
    
    # 3.2. Define the Strategy
    strategy = fl.server.strategy.FedAvg(
        min_fit_clients=NUM_CLIENTS,
        min_available_clients=NUM_CLIENTS,
        # UPGRADE: Increased local epochs to 10 for better learning per round
        on_fit_config_fn=lambda server_round: {"epochs": 10}, 
        evaluate_metrics_aggregation_fn=aggregate_metrics_fn,
        initial_parameters=get_initial_parameters(),
    )

    print(f"Starting Flower server on {DEVICE}...")
    
    # 3.3. Start the server
    history = fl.server.start_server(
        server_address="0.0.0.0:8080",
        config=fl.server.ServerConfig(num_rounds=NUM_ROUNDS),
        strategy=strategy,
    )
    
    # --- STEP 4: ROBUST LOGGING BLOCK ---
    final_metrics = []
    accuracy_results = []
    
    # Priority Search for Metrics
    if hasattr(history, 'metrics_distributed_evaluate') and 'accuracy' in history.metrics_distributed_evaluate:
        print("DEBUG: Found metrics in 'metrics_distributed_evaluate'")
        accuracy_results = history.metrics_distributed_evaluate['accuracy']
    elif hasattr(history, 'metrics_distributed_fit') and 'accuracy' in history.metrics_distributed_fit:
        print("DEBUG: Found metrics in 'metrics_distributed_fit'")
        accuracy_results = history.metrics_distributed_fit['accuracy']
    elif hasattr(history, 'metrics_distributed') and 'accuracy' in history.metrics_distributed:
        print("DEBUG: Found metrics in 'metrics_distributed'")
        accuracy_results = history.metrics_distributed['accuracy']

    if accuracy_results:
        for rnd_num, acc_val in accuracy_results:
            final_metrics.append({
                "round": rnd_num,
                "accuracy": acc_val,
            })
    else:
        print("CRITICAL DEBUG: Could not find 'accuracy' in history object.")

    # Write Metrics to JSON
    with open(METRICS_FILE, 'w') as f:
        json.dump(final_metrics, f, indent=4)
    print(f"\n✅ Metrics saved to {METRICS_FILE}")

    # --- STEP 5: SAVE MODEL FOR DASHBOARD ---
    print("Saving global model structure for dashboard...")
    final_model = get_model()
    torch.save(final_model.state_dict(), MODEL_FILE)
    print(f"✅ Model saved to {MODEL_FILE}")