import numpy as np
import medmnist
from medmnist import INFO
from PIL import Image
from tqdm import tqdm
import os
import torch
from torch.utils.data import Subset

# --- Configuration ---
# Current project root path (where setup_project.py is)
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))

# CRITICAL: This is the location where the MedMNIST library expects to find the .npz file.
# You successfully moved the file here: /home/csd07/.medmnist
DATA_ROOT = os.path.join(os.path.expanduser('~'), '.medmnist') 
DATA_FLAG = "pneumoniamnist"
HOSPITALS = ["Hospital_A", "Hospital_B"]
NUM_CLIENTS = len(HOSPITALS)

def save_images(images: np.ndarray, labels: np.ndarray, client_id: str, base_path: str, split_type: str):
    """
    Saves numpy arrays as .png image files into a structured folder 
    for federated distribution.
    Structure: /dataset/{client_id}/{split_type}/{label}/image_id.png
    """
    # Define the base save path for this client and split
    save_dir = os.path.join(base_path, client_id, split_type)
    
    print(f"\nSaving {len(images)} samples for {client_id} ({split_type})...")
    
    for i in tqdm(range(len(images)), desc=f"Saving {client_id} {split_type}"):
        img_array = images[i].squeeze()  # Removes the single channel dimension (28, 28)
        label = labels[i].item()         # Extracts scalar label
        
        # Create the final directory: /.../split/label/
        final_path = os.path.join(save_dir, str(label))
        os.makedirs(final_path, exist_ok=True)
        
        # Convert numpy array to PIL Image (using 'L' for grayscale)
        img = Image.fromarray(img_array.astype(np.uint8), mode='L') 
        
        # Save the image with a five-digit zero-padded index
        img.save(os.path.join(final_path, f'{i:05d}.png'))

def split_data_indices(total_samples, num_clients):
    """
    Generates non-overlapping, randomly permuted indices for splitting the dataset 
    into 'num_clients' partitions (IID split).
    """
    # Randomly permute indices for a fair, IID split
    indices = torch.randperm(total_samples).tolist()
    
    # Calculate the size of each client's dataset (simple equal split)
    client_size = total_samples // num_clients
    
    split_indices = []
    start = 0
    for i in range(num_clients):
        end = start + client_size
        
        # Ensure the last client gets any remaining samples
        if i == num_clients - 1:
            end = total_samples 
            
        split_indices.append(indices[start:end])
        start = end
        
    return split_indices

def main():
    info = INFO[DATA_FLAG]
    DataClass = getattr(medmnist, info['python_class'])
    
    # Define dataset splits to process
    splits = ['train', 'val', 'test']
    
    # 1. Prepare Base Directories
    dataset_base_dir = os.path.join(PROJECT_ROOT, 'dataset')
    os.makedirs(dataset_base_dir, exist_ok=True)
    
    # Set seed for reproducible splits
    torch.manual_seed(42)

    for split_type in splits:
        print(f"\n--- Processing {split_type} Split ---")
        
        # 2. Initialize the full dataset for the current split
        # CRITICAL FIX: download=False is required now that the file is local.
        full_dataset = DataClass(
            root=DATA_ROOT, 
            split=split_type, 
            transform=None, # Use raw data for saving (no transforms applied yet)
            download=False 
        )
        
        total_samples = len(full_dataset)
        print(f"Total samples in {split_type} split: {total_samples}")

        # 3. Split indices for clients
        client_indices = split_data_indices(total_samples, NUM_CLIENTS)

        # 4. Create Subsets and Save Client Data
        for i, client_id in enumerate(HOSPITALS):
            indices = client_indices[i]
            
            # Extract actual image and label arrays from the full dataset using the indices
            # .imgs and .labels are the numpy arrays stored inside the MedMNIST object
            client_images = full_dataset.imgs[indices]
            client_labels = full_dataset.labels[indices]

            # Save the data to the respective client folder (e.g., dataset/Hospital_A)
            save_images(
                images=client_images, 
                labels=client_labels, 
                client_id=client_id, 
                base_path=dataset_base_dir, 
                split_type=split_type
            )
    
    print("\n✅ All datasets split and saved successfully!")


if __name__ == '__main__':
    main()