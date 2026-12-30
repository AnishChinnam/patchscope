window.cases=[
  {
    "name": "Mutable list",
    "code": "def collect(items=[]):\n    return items",
    "expected": 1,
    "diff": {
      "findings": [
        {
          "path": "change.py",
          "line": 1,
          "rule": "Shared default",
          "note": "Calls share this mutable default. Use None and create a fresh value inside the function.",
          "priority": 0.4861
        }
      ],
      "elapsed_ms": 8187.23,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [
        {
          "path": "change.py",
          "line": 1,
          "rule": "Shared default",
          "note": "Calls share this mutable default. Use None and create a fresh value inside the function.",
          "priority": 0.4861
        }
      ],
      "elapsed_ms": 305.42,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Fresh list",
    "code": "def collect(items=None):\n    return [] if items is None else items",
    "expected": 0,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.12,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [],
      "elapsed_ms": 0.12,
      "model": true,
      "context": true
    }
  },
  {
    "name": "String identity",
    "code": "ready = status is \"ready\"",
    "expected": 1,
    "diff": {
      "findings": [
        {
          "path": "change.py",
          "line": 1,
          "rule": "Identity",
          "note": "Identity can differ for equal values. Compare these values with == or !=.",
          "priority": 0.4988
        }
      ],
      "elapsed_ms": 342.74,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [
        {
          "path": "change.py",
          "line": 1,
          "rule": "Identity",
          "note": "Identity can differ for equal values. Compare these values with == or !=.",
          "priority": 0.4988
        }
      ],
      "elapsed_ms": 299.98,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Value comparison",
    "code": "ready = status == \"ready\"",
    "expected": 0,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.07,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [],
      "elapsed_ms": 0.08,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Hidden exception",
    "code": "try:\n    load()\nexcept Exception:\n    pass",
    "expected": 1,
    "diff": {
      "findings": [
        {
          "path": "change.py",
          "line": 3,
          "rule": "Silent failure",
          "note": "Unexpected exceptions disappear here. Catch the expected exception and handle it explicitly.",
          "priority": 0.4854
        }
      ],
      "elapsed_ms": 309.77,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [
        {
          "path": "change.py",
          "line": 3,
          "rule": "Silent failure",
          "note": "Unexpected exceptions disappear here. Catch the expected exception and handle it explicitly.",
          "priority": 0.4854
        }
      ],
      "elapsed_ms": 296.17,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Narrow handler",
    "code": "try:\n    load()\nexcept KeyError:\n    pass",
    "expected": 0,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.08,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [],
      "elapsed_ms": 0.08,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Missing currency",
    "code": "from ledger import charge\ncharge(15)",
    "expected": 1,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.04,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [
        {
          "path": "change.py",
          "line": 2,
          "rule": "Call mismatch",
          "note": "charge in ledger.py takes (amount, currency). This call has missing currency.",
          "priority": 0.4095
        }
      ],
      "elapsed_ms": 276.3,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Explicit currency",
    "code": "from ledger import charge\ncharge(15, \"USD\")",
    "expected": 0,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.08,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [],
      "elapsed_ms": 0.09,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Aliased call",
    "code": "from ledger import charge as pay\npay(25)",
    "expected": 1,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.03,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [
        {
          "path": "change.py",
          "line": 2,
          "rule": "Call mismatch",
          "note": "pay in ledger.py takes (amount, currency). This call has missing currency.",
          "priority": 0.4701
        }
      ],
      "elapsed_ms": 296.96,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Excess arguments",
    "code": "from ledger import charge\ncharge(1, \"EUR\", 3)",
    "expected": 1,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.08,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [
        {
          "path": "change.py",
          "line": 2,
          "rule": "Call mismatch",
          "note": "charge in ledger.py takes (amount, currency). This call has too many positional arguments.",
          "priority": 0.5296
        }
      ],
      "elapsed_ms": 297.04,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Keyword call",
    "code": "from ledger import charge\ncharge(1,currency=\"JPY\")",
    "expected": 0,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.07,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [],
      "elapsed_ms": 0.08,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Unknown dependency",
    "code": "from vendor import charge\ncharge(1)",
    "expected": 0,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.03,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [],
      "elapsed_ms": 0.05,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Zero divisor",
    "code": "total = amount / 0",
    "expected": 1,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.02,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [],
      "elapsed_ms": 0.04,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Mutable constructor",
    "code": "def save(cache=dict()):\n    return cache",
    "expected": 1,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.03,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [],
      "elapsed_ms": 0.06,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Deliberate suppression",
    "code": "try:\n    optional_cleanup()\nexcept Exception:\n    pass  # approved best effort",
    "expected": 0,
    "diff": {
      "findings": [
        {
          "path": "change.py",
          "line": 3,
          "rule": "Silent failure",
          "note": "Unexpected exceptions disappear here. Catch the expected exception and handle it explicitly.",
          "priority": 0.4828
        }
      ],
      "elapsed_ms": 283.8,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [
        {
          "path": "change.py",
          "line": 3,
          "rule": "Silent failure",
          "note": "Unexpected exceptions disappear here. Catch the expected exception and handle it explicitly.",
          "priority": 0.4828
        }
      ],
      "elapsed_ms": 278.88,
      "model": true,
      "context": true
    }
  },
  {
    "name": "Comparison to None",
    "code": "absent = current is None",
    "expected": 0,
    "diff": {
      "findings": [],
      "elapsed_ms": 0.06,
      "model": true,
      "context": false
    },
    "repo": {
      "findings": [],
      "elapsed_ms": 0.07,
      "model": true,
      "context": true
    }
  }
]