# Contributing

## Development Setup

```bash
git clone https://github.com/migfc/sm-t113nu-goyavewifi-fixes-.git
cd sm-t113nu-goyavewifi-fixes-

# Create module structure
mkdir -p src/modules/<new_module_name>
touch src/modules/<new_module_name>/__init__.py
```

## Creating a New Module

1. Create the module class in `src/modules/<name>.py`:

```python
from src.modules.base_module import BaseModule

class MyFeatureModule(BaseModule):
    name = "my-feature"
    description = "My feature description"

    def debug(self) -> bool:
        # Implement diagnostic collection
        pass

    def install(self, source_dir=None, dry_run=False) -> bool:
        # Implement installation logic
        pass

    def health_check(self) -> bool:
        # Implement verification
        pass
```

2. Register in `src/cli/main.py`:

```python
MODULES = {
    "wifi-p2p": WifiP2PModule,
    "my-feature": MyFeatureModule,  # Add here
}
```

## Running Tests

```bash
# Unit tests only
./bin/goyave-cli test --unit

# All tests
./bin/goyave-cli test
```

## Commit Convention

Use Conventional Commits:

- `feat(module): add new feature`
- `fix(cli): resolve issue`
- `docs(readme): update documentation`
- `refactor(core): restructure code`

## Branch Convention

- `main` - stable releases
- `fix/*` - bug fixes
- `feature/*` - new features