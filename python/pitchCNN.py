import torch.nn as nn
class PitchCNN(nn.Module):
    def __init__(self, n_classes=225):
        super().__init__()

        self.net = nn.Sequential(
            nn.Conv2d(1, 24, kernel_size=(5, 1), padding=(2, 0)),
            nn.BatchNorm2d(24),
            nn.ReLU(),

            nn.Conv2d(24, 32, kernel_size=(5, 1), padding=(2, 0)),
            nn.BatchNorm2d(32),
            nn.ReLU(),
            nn.MaxPool2d((2, 1)),

            nn.Conv2d(32, 64, kernel_size=(5, 1), padding=(2, 0)),
            nn.BatchNorm2d(64),
            nn.ReLU(),
            nn.MaxPool2d((2, 1)),

            nn.Conv2d(64, 96, kernel_size=(3, 1), padding=(1, 0)),
            nn.BatchNorm2d(96),
            nn.ReLU(),

            nn.AdaptiveAvgPool2d((1, 1)),
        )

        self.fc = nn.Sequential(
            nn.Dropout(0.2),
            nn.Linear(96, 128),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(128, n_classes),
        )

    def forward(self, x):
        x = self.net(x)
        x = x.flatten(1)
        return self.fc(x)
    
class SwiftF0CNN(nn.Module):
    def __init__(self, n_classes=225):
        super().__init__()

        self.features = nn.Sequential(
            nn.Conv2d(1, 8, kernel_size=(5, 1), padding=(2, 0)),
            nn.BatchNorm2d(8),
            nn.ReLU(),

            nn.Conv2d(8, 16, kernel_size=(5, 1), padding=(2, 0)),
            nn.BatchNorm2d(16),
            nn.ReLU(),

            nn.Conv2d(16, 32, kernel_size=(5, 1), padding=(2, 0)),
            nn.BatchNorm2d(32),
            nn.ReLU(),

            nn.Conv2d(32, 64, kernel_size=(5, 1), padding=(2, 0)),
            nn.BatchNorm2d(64),
            nn.ReLU(),
        )

        self.proj = nn.Sequential(
            nn.Conv1d(64, 64, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.Conv1d(64, 1, kernel_size=1),
            nn.Flatten(),
            nn.Linear(64, n_classes)
        )

    def forward(self, x):
        # [B, 1, 64, 1]
        x = self.features(x)
        # [B, 64, 64, 1]
        x = x.squeeze(-1)
        # [B, 64, 64]
        x = self.proj(x)
        return x