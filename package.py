name="footman"
version = "0.1.0"

requires = [
    "qtawesome>=1.4.0",
    "qtpy>=2.4.3",
    "shotgun-api3",
    "superqt>=0.7.6",
]

build_requires = ["python"]

def commands():
    env.PYTHONPATH.prepend("{root}/src")