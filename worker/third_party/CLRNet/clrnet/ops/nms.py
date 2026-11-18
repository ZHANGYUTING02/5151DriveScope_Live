# Copyright (c) 2018, Grégoire Payen de La Garanderie, Durham University
# All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
# * Redistributions of source code must retain the above copyright notice, this
#   list of conditions and the following disclaimer.
#
# * Redistributions in binary form must reproduce the above copyright notice,
#   this list of conditions and the following disclaimer in the documentation
#   and/or other materials provided with the distribution.
#
# * Neither the name of the copyright holder nor the names of its
#   contributors may be used to endorse or promote products derived from
#   this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE
# FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL
# DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR
# SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER
# CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY,
# OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

import torch


def nms(boxes, scores, overlap, top_k):
    """CPU fallback for CLRNet's CUDA NMS extension.

    CLRNet stores lane proposals as [x1, y1, x2, y2, ... lane points].
    The extension is optional for this macOS CPU worker, so suppress proposals
    using their first four decoded coordinates and retain the same return shape.
    """
    if boxes.numel() == 0:
        return boxes.new_zeros((0,), dtype=torch.long), 0, boxes.new_zeros((0,))
    order = scores.argsort(descending=True)
    keep = []
    while order.numel() > 0 and len(keep) < top_k:
        current = int(order[0]); keep.append(current)
        if order.numel() == 1: break
        rest = order[1:]
        x1 = torch.maximum(boxes[rest, 0], boxes[current, 0])
        y1 = torch.maximum(boxes[rest, 1], boxes[current, 1])
        x2 = torch.minimum(boxes[rest, 2], boxes[current, 2])
        y2 = torch.minimum(boxes[rest, 3], boxes[current, 3])
        inter = (x2 - x1).clamp(min=0) * (y2 - y1).clamp(min=0)
        area_current = (boxes[current, 2] - boxes[current, 0]).clamp(min=0) * (boxes[current, 3] - boxes[current, 1]).clamp(min=0)
        area_rest = (boxes[rest, 2] - boxes[rest, 0]).clamp(min=0) * (boxes[rest, 3] - boxes[rest, 1]).clamp(min=0)
        iou = inter / (area_current + area_rest - inter + 1e-6)
        order = rest[iou <= overlap / 100.0]
    kept = torch.tensor(keep, dtype=torch.long, device=boxes.device)
    return kept, len(keep), boxes[kept]
