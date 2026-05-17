import torch
import torch.nn.functional as F
from torch_geometric.nn import GCNConv, global_mean_pool

class MyoGNN(torch.nn.Module):
    """
    Graph Neural Network for Neuromuscular Kinematics.
    Maps sEMG activation nodes and joint nodes to torque predictions.
    """
    def __init__(self, num_node_features, hidden_channels, out_channels):
        super(MyoGNN, self).__init__()
        self.conv1 = GCNConv(num_node_features, hidden_channels)
        self.conv2 = GCNConv(hidden_channels, hidden_channels)
        self.conv3 = GCNConv(hidden_channels, hidden_channels)
        self.lin = torch.nn.Linear(hidden_channels, out_channels)

    def forward(self, x, edge_index, batch):
        # 1. Node feature transformation
        x = self.conv1(x, edge_index)
        x = x.relu()
        x = self.conv2(x, edge_index)
        x = x.relu()
        x = self.conv3(x, edge_index)

        # 2. Readout layer (Graph-level representation)
        x = global_mean_pool(x, batch)

        # 3. Final classifier/regressor
        x = F.dropout(x, p=0.5, training=self.training)
        x = self.lin(x)
        
        return x

def create_mock_batch():
    # Example: 4 nodes (2 muscles, 2 joints), 4 edges
    x = torch.randn((4, 16)) # 16 features per node (windowed EMG/IMU)
    edge_index = torch.tensor([[0, 1, 1, 2, 2, 3], [1, 0, 2, 1, 3, 2]], dtype=torch.long)
    batch = torch.tensor([0, 0, 0, 0], dtype=torch.long)
    return x, edge_index, batch

if __name__ == "__main__":
    model = MyoGNN(num_node_features=16, hidden_channels=64, out_channels=1)
    x, edge_index, batch = create_mock_batch()
    out = model(x, edge_index, batch)
    print(f"Model Inference Output (Predicted Torque): {out.item():.4f} Nm")
