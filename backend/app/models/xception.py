"""
XceptionNet architecture definition for deepfake detection.

Reference: F. Chollet, "Xception: Deep Learning with Depthwise Separable
Convolutions", CVPR 2017.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F


class SeparableConv2d(nn.Module):
    """Depthwise separable convolution (depthwise + pointwise)."""

    def __init__(self, in_channels: int, out_channels: int, kernel_size: int = 1,
                 stride: int = 1, padding: int = 0, bias: bool = False):
        super().__init__()
        self.depthwise = nn.Conv2d(
            in_channels, in_channels, kernel_size,
            stride=stride, padding=padding, groups=in_channels, bias=bias,
        )
        self.pointwise = nn.Conv2d(in_channels, out_channels, 1, bias=bias)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.pointwise(self.depthwise(x))


class Block(nn.Module):
    """Xception residual block with 1-3 SeparableConv2d layers."""

    def __init__(self, in_filters: int, out_filters: int, reps: int,
                 strides: int = 1, start_with_relu: bool = True,
                 grow_first: bool = True):
        super().__init__()
        if out_filters != in_filters or strides != 1:
            self.skip = nn.Sequential(
                nn.Conv2d(in_filters, out_filters, 1, stride=strides, bias=False),
                nn.BatchNorm2d(out_filters),
            )
        else:
            self.skip = None

        layers: list[nn.Module] = []
        filters = in_filters
        if grow_first:
            layers.extend((nn.ReLU(inplace=True), SeparableConv2d(in_filters, out_filters, 3, stride=1, padding=1), nn.BatchNorm2d(out_filters)))
            filters = out_filters

        for _ in range(reps - 1):
            layers.extend((nn.ReLU(inplace=True), SeparableConv2d(filters, filters, 3, stride=1, padding=1), nn.BatchNorm2d(filters)))

        if not grow_first:
            layers.extend((nn.ReLU(inplace=True), SeparableConv2d(in_filters, out_filters, 3, stride=1, padding=1), nn.BatchNorm2d(out_filters)))

        if not start_with_relu:
            layers = layers[1:]
        else:
            layers[0] = nn.ReLU(inplace=True)

        if strides != 1:
            layers.append(nn.MaxPool2d(3, strides, 1))
        self.rep = nn.Sequential(*layers)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out = self.rep(x)
        skip = self.skip(x) if self.skip is not None else x
        return out + skip


class XceptionNet(nn.Module):
    """XceptionNet adapted for binary deepfake detection."""

    def __init__(self, num_classes: int = 2, dropout: float = 0.5):
        super().__init__()
        self.conv1 = nn.Conv2d(3, 32, 3, stride=2, padding=0, bias=False)
        self.bn1 = nn.BatchNorm2d(32)
        self.relu = nn.ReLU(inplace=True)
        self.conv2 = nn.Conv2d(32, 64, 3, bias=False)
        self.bn2 = nn.BatchNorm2d(64)

        self.block1 = Block(64, 128, 2, 2, start_with_relu=False, grow_first=True)
        self.block2 = Block(128, 256, 2, 2, start_with_relu=True, grow_first=True)
        self.block3 = Block(256, 728, 2, 2, start_with_relu=True, grow_first=True)
        self.block4 = Block(728, 728, 3, 1, start_with_relu=True, grow_first=True)
        self.block5 = Block(728, 728, 3, 1, start_with_relu=True, grow_first=True)
        self.block6 = Block(728, 728, 3, 1, start_with_relu=True, grow_first=True)
        self.block7 = Block(728, 728, 3, 1, start_with_relu=True, grow_first=True)
        self.block8 = Block(728, 728, 3, 1, start_with_relu=True, grow_first=True)
        self.block9 = Block(728, 728, 3, 1, start_with_relu=True, grow_first=True)
        self.block10 = Block(728, 728, 3, 1, start_with_relu=True, grow_first=True)
        self.block11 = Block(728, 728, 3, 1, start_with_relu=True, grow_first=True)
        self.block12 = Block(728, 1024, 2, 2, start_with_relu=True, grow_first=False)

        self.conv3 = SeparableConv2d(1024, 1536, 3, stride=1, padding=1)
        self.bn3 = nn.BatchNorm2d(1536)
        self.conv4 = SeparableConv2d(1536, 2048, 3, stride=1, padding=1)
        self.bn4 = nn.BatchNorm2d(2048)
        self.last_linear = nn.Sequential(nn.Dropout(p=dropout), nn.Linear(2048, num_classes))

    def features(self, x: torch.Tensor) -> torch.Tensor:
        x = self.relu(self.bn1(self.conv1(x)))
        x = self.relu(self.bn2(self.conv2(x)))
        for block in (self.block1, self.block2, self.block3, self.block4, self.block5, self.block6,
                      self.block7, self.block8, self.block9, self.block10, self.block11, self.block12):
            x = block(x)
        x = self.relu(self.bn3(self.conv3(x)))
        return self.relu(self.bn4(self.conv4(x)))

    def logits(self, features: torch.Tensor) -> torch.Tensor:
        x = F.adaptive_avg_pool2d(features, (1, 1))
        return self.last_linear(x.view(x.size(0), -1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.logits(self.features(x))


def build_model(num_classes: int = 2) -> XceptionNet:
    """Factory helper."""
    return XceptionNet(num_classes=num_classes)
