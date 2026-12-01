#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""兼容入口：简历 QC v2（实际实现见同目录 resume_qc_v2.py）。

保留此文件名，是为了不破坏 SKILL.md 与既有命令中的 scripts/resume_qc.py 调用。
"""

import sys

from resume_qc_v2 import main


if __name__ == "__main__":
    sys.exit(main())
