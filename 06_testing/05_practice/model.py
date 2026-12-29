"""BC-модель (CNN + MLP) и RL-политика (MLP) для PandaPickCube."""

import torch
import torch.nn as nn
import timm


class BCPolicy(nn.Module):
    """Зрение, энкодеры суставов или обе модальности."""

    def __init__(
        self,
        action_dim: int = 8,
        encoder_name: str = "resnet18",
        proprio_dim: int = 16,
        use_image: bool = True,
        use_proprio: bool = False,
        proprio_mean=None,
        proprio_std=None,
        proprio_encoder_type: str = "mlp",
    ):
        super().__init__()
        if not use_image and not use_proprio:
            raise ValueError("Нужно включить хотя бы одну модальность.")
        if proprio_encoder_type not in {"mlp", "identity"}:
            raise ValueError("proprio_encoder_type должен быть mlp или identity.")
        self.use_image = use_image
        self.use_proprio = use_proprio
        self.proprio_encoder_type = proprio_encoder_type
        width = 0
        if use_image:
            self.encoder = timm.create_model(encoder_name, pretrained=False, num_classes=0)
            width += self.encoder.num_features
        if use_proprio:
            mean = torch.zeros(proprio_dim) if proprio_mean is None else torch.as_tensor(proprio_mean)
            std = torch.ones(proprio_dim) if proprio_std is None else torch.as_tensor(proprio_std)
            if mean.shape != (proprio_dim,) or std.shape != mean.shape or (std < 0).any():
                raise ValueError("Invalid train statistics")
            self.register_buffer("proprio_mean", mean.detach().float().clone())
            self.register_buffer("proprio_std", std.detach().float().clone())
            if proprio_encoder_type == "mlp":
                self.proprio_encoder = nn.Sequential(nn.Linear(proprio_dim, 64), nn.ReLU(),
                                                     nn.Linear(64, 64), nn.ReLU())
                width += 64
            else:
                self.proprio_encoder = nn.Identity()
                width += proprio_dim
        self.decoder = nn.Sequential(nn.Linear(width, 256), nn.ReLU(), nn.Linear(256, 128),
                                     nn.ReLU(), nn.Linear(128, action_dim), nn.Tanh())

    def fuse(self, visual=None, proprio=None):
        features = [visual] if self.use_image else []
        if self.use_proprio:
            if proprio is None or proprio.ndim != 2 or proprio.shape[1] != self.proprio_mean.numel():
                raise ValueError("Expected proprio (B,16)")
            z = (proprio - self.proprio_mean) / (self.proprio_std + 1e-6)
            features.append(self.proprio_encoder(z))
        return self.decoder(torch.cat(features, dim=-1))

    def forward(self, obs=None, proprio=None):
        visual = None
        if self.use_image:
            if obs is None or obs.ndim != 4 or obs.shape[1] != 3 or obs.dtype != torch.float32:
                raise ValueError("Expected RGB float32 BCHW")
            visual = self.encoder(obs)
        return self.fuse(visual, proprio)


class RLPolicy(nn.Module):
    """MLP-политика для privileged state → action."""

    def __init__(self, state_dim: int = 29, action_dim: int = 8,
                 hidden_dims: tuple = (512, 256, 128)):
        super().__init__()
        layers = []
        in_dim = state_dim
        for h in hidden_dims:
            layers.extend([nn.Linear(in_dim, h), nn.ELU()])
            in_dim = h
        layers.append(nn.Linear(in_dim, action_dim))
        layers.append(nn.Tanh())
        self.net = nn.Sequential(*layers)

    def forward(self, state: torch.Tensor) -> torch.Tensor:
        return self.net(state)
