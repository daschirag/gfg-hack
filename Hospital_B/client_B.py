import sys
import os

# --- PATH SETUP ---
current_script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_script_dir, '..'))
sys.path.insert(0, project_root) 

import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader
import flwr as fl
from collections import OrderedDict
from architecture import get_model
from sklearn.metrics import f1_score 

# --- Configuration ---
DEVICE = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")

def load_data(client_id: str):
    """Load training, validation, and test data."""
    # FIX: Relative path for Linux/WSL compatibility
    data_dir = os.path.join("dataset", client_id)

    transform = transforms.Compose([
        transforms.Grayscale(num_output_channels=1), 
        transforms.ToTensor(), 
    ])
    
    if not os.path.exists(data_dir):
        print(f"ERROR: Dataset not found at {data_dir}.")
        sys.exit(1)

    train_dataset = datasets.ImageFolder(os.path.join(data_dir, "train"), transform=transform)
    val_dataset = datasets.ImageFolder(os.path.join(data_dir, "val"), transform=transform)
    test_dataset = datasets.ImageFolder(os.path.join(data_dir, "test"), transform=transform)

    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32)
    test_loader = DataLoader(test_dataset, batch_size=32)
    
    return train_loader, val_loader, test_loader

# --- Model Components ---
net = get_model().to(DEVICE)
criterion = torch.nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(net.parameters(), lr=0.001)

def set_parameters(net, parameters):
    params_dict = zip(net.state_dict().keys(), parameters)
    state_dict = OrderedDict({k: torch.tensor(v) for k, v in params_dict})
    net.load_state_dict(state_dict, strict=True)

def get_parameters(net):
    return [val.cpu().numpy() for _, val in net.state_dict().items()]

def train(net, trainloader, optimizer, epochs: int):
    net.train()
    for _ in range(epochs):
        for inputs, labels in trainloader:
            inputs, labels = inputs.to(DEVICE), labels.to(DEVICE)
            optimizer.zero_grad()
            outputs = net(inputs)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer.step()

def test_step(net, loader):
    net.eval()
    loss, total, correct = 0.0, 0, 0
    y_true, y_pred = [], []
    
    with torch.no_grad():
        for inputs, labels in loader:
            inputs, labels = inputs.to(DEVICE), labels.to(DEVICE)
            outputs = net(inputs)
            loss += criterion(outputs, labels).item()
            
            _, predicted = torch.max(outputs.data, 1)
            total += labels.size(0)
            correct += (predicted == labels).sum().item()
            
            y_true.extend(labels.cpu().numpy())
            y_pred.extend(predicted.cpu().numpy())
            
    accuracy = correct / total
    f1 = f1_score(y_true, y_pred, average='weighted', labels=[0,1], zero_division=0)
    
    return loss / len(loader), accuracy, f1

# --- Flower Client ---
class PneumoniaClient(fl.client.NumPyClient):
    def get_parameters(self, config):
        return get_parameters(net)

    def fit(self, parameters, config):
        set_parameters(net, parameters)
        train(net, trainloader, optimizer, epochs=10) 
        return get_parameters(net), len(trainloader.dataset), {}

    def evaluate(self, parameters, config):
        set_parameters(net, parameters)
        val_loss, val_acc, val_f1 = test_step(net, valloader)
        test_loss, test_acc, test_f1 = test_step(net, testloader)
        
        return val_loss, len(valloader.dataset), {
            "val_accuracy": val_acc,
            "test_accuracy": test_acc,
            "val_f1": val_f1,
            "test_f1": test_f1
        }

if __name__ == "__main__":
    # FIX: Using simple folder name "Hospital_B"
    trainloader, valloader, testloader = load_data("Hospital_B")
    fl.client.start_client(server_address="127.0.0.1:8080", client=PneumoniaClient().to_client())