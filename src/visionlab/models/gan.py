"""Minimal DCGAN: the genuinely few-MB image generator.

Training and sampling share one model definition. Output is 64px and low
quality; this is the size/quality extreme, not the quality-focused path.
"""

from __future__ import annotations

import json
from pathlib import Path

import torch
import torchvision
from torch import nn
from torch.utils.data import DataLoader
from torchvision import datasets, transforms

from ..logging_config import logger
from ..security import validate_directory, validate_file, validate_output_path

Z_DIM = 100
IMAGE_SIZE = 64
CHANNELS = 3


class Generator(nn.Module):
    def __init__(self, z_dim: int = Z_DIM) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.ConvTranspose2d(z_dim, 512, 4, 1, 0, bias=False),
            nn.BatchNorm2d(512), nn.ReLU(True),
            nn.ConvTranspose2d(512, 256, 4, 2, 1, bias=False),
            nn.BatchNorm2d(256), nn.ReLU(True),
            nn.ConvTranspose2d(256, 128, 4, 2, 1, bias=False),
            nn.BatchNorm2d(128), nn.ReLU(True),
            nn.ConvTranspose2d(128, 64, 4, 2, 1, bias=False),
            nn.BatchNorm2d(64), nn.ReLU(True),
            nn.ConvTranspose2d(64, CHANNELS, 4, 2, 1, bias=False),
            nn.Tanh(),
        )

    def forward(self, noise: torch.Tensor) -> torch.Tensor:
        return self.net(noise)


class Discriminator(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.net = nn.Sequential(
            nn.Conv2d(CHANNELS, 64, 4, 2, 1, bias=False),
            nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(64, 128, 4, 2, 1, bias=False),
            nn.BatchNorm2d(128), nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(128, 256, 4, 2, 1, bias=False),
            nn.BatchNorm2d(256), nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(256, 512, 4, 2, 1, bias=False),
            nn.BatchNorm2d(512), nn.LeakyReLU(0.2, inplace=True),
            nn.Conv2d(512, 1, 4, 1, 0, bias=False),
            nn.Sigmoid(),
        )

    def forward(self, image: torch.Tensor) -> torch.Tensor:
        return self.net(image)


def train(data_dir: str | Path, out: str | Path, *, epochs: int = 50,
          batch_size: int = 32) -> Path:
    source = validate_directory(data_dir)
    target = validate_output_path(out)
    transform = transforms.Compose([
        transforms.Resize(IMAGE_SIZE),
        transforms.CenterCrop(IMAGE_SIZE),
        transforms.ToTensor(),
        transforms.Normalize([0.5] * CHANNELS, [0.5] * CHANNELS),
    ])
    dataset = datasets.ImageFolder(str(source), transform=transform)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=True,
                        num_workers=2, drop_last=True)
    generator, discriminator = Generator(), Discriminator()
    opt_g = torch.optim.Adam(generator.parameters(), 2e-4, (0.5, 0.999))
    opt_d = torch.optim.Adam(discriminator.parameters(), 2e-4, (0.5, 0.999))
    criterion = nn.BCELoss()

    for epoch in range(epochs):
        for real, _ in loader:
            size = real.size(0)
            real_label = torch.ones(size, 1, 1, 1)
            fake_label = torch.zeros(size, 1, 1, 1)
            opt_d.zero_grad()
            loss_real = criterion(discriminator(real), real_label)
            fake = generator(torch.randn(size, Z_DIM, 1, 1))
            loss_fake = criterion(discriminator(fake.detach()), fake_label)
            loss_d = (loss_real + loss_fake) / 2
            loss_d.backward()
            opt_d.step()
            opt_g.zero_grad()
            loss_g = criterion(discriminator(fake), real_label)
            loss_g.backward()
            opt_g.step()
        logger.info("epoch %d/%d D=%.4f G=%.4f", epoch + 1, epochs,
                    loss_d.item(), loss_g.item())
        torch.save(generator.state_dict(), target)
    return target


def sample(checkpoint: str | Path, out: str | Path, *, count: int = 16,
           seed: int | None = None) -> Path:
    source = validate_file(checkpoint, {".pt", ".pth", ".safetensors"})
    target = validate_output_path(out)
    generator = Generator()
    generator.load_state_dict(torch.load(source, map_location="cpu", weights_only=True))
    generator.eval()
    if seed is not None:
        torch.manual_seed(seed)
    with torch.inference_mode():
        samples = generator(torch.randn(count, Z_DIM, 1, 1))
    torchvision.utils.save_image(samples, target, nrow=4, normalize=True)
    return target
