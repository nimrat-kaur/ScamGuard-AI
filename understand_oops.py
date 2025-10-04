# OOP Learning Example
"""
OOP Concepts Learning Example
Demonstrates class usage patterns similar to our ScamDetector
"""

class Executor:
    """
    A simple class that:
    - stores a 'strategy' when created (__init__)
    - has a normal method: run()
    - can be called like a function: obj(...) via __call__
    """

    _instances = 0

    def __init__(self, strategy: str = "default"):
        # __init__ runs when you CREATE the object
        self.strategy = strategy
        self.calls = 0
        Executor._instances += 1
        print(f"[__init__] Executor created with strategy='{self.strategy}'")

    def run(self, text: str) -> str:
        # A normal method: called as obj.run(...)
        return f"[run] ({self.strategy}) -> {text.upper()}"

    def __call__(self, text: str) -> str:
        # __call__ lets the OBJECT itself be called like a function: obj(...)
        self.calls += 1
        return f"[__call__ #{self.calls}] ({self.strategy}) -> {text}"
    
    @classmethod
    def created_count(cls) -> int:
        """
        Class method: called on the CLASS (Executor.created_count()).
        Receives the class as 'cls', not an object as 'self'.
        """
        return cls._instances

    @classmethod
    def with_preset(cls, name: str) -> "Executor":
        """
        Alternate constructor: make objects with a named preset.
        """
        presets = {"fast": "fast", "safe": "safe", "default": "default"}
        return cls(strategy=presets.get(name, "default"))    

if __name__ == "__main__":
    print("Instances so far:", Executor.created_count())  # 0

    exe = Executor(strategy="fast")        # __init__ runs
    print("Instances so far:", Executor.created_count())  # 1

    print(exe.run("hello world"))          # instance method
    print(exe("hello world"))              # __call__
    print(exe("another call"))             # __call__ again

    # Use classmethod as an alternate constructor
    exe2 = Executor.with_preset("safe")
    print("Instances so far:", Executor.created_count())  # 2
    print(exe2.run("hi"))
    print(exe2("hi"))