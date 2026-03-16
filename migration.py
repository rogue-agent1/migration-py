#!/usr/bin/env python3
"""Database migration system."""
import json, os, sys, time

class Migration:
    def __init__(self, version, description, up_fn, down_fn):
        self.version=version; self.desc=description; self.up=up_fn; self.down=down_fn

class Migrator:
    def __init__(self):
        self.migrations=[]; self.current_version=0; self.history=[]
    def add(self, version, desc, up, down):
        self.migrations.append(Migration(version,desc,up,down))
        self.migrations.sort(key=lambda m:m.version)
    def migrate_up(self, target=None):
        target=target or (self.migrations[-1].version if self.migrations else 0)
        applied=[]
        for m in self.migrations:
            if m.version>self.current_version and m.version<=target:
                m.up(); self.current_version=m.version
                self.history.append(("UP",m.version,m.desc,time.time()))
                applied.append(m.version)
        return applied
    def migrate_down(self, target=0):
        rolled=[]
        for m in reversed(self.migrations):
            if m.version<=self.current_version and m.version>target:
                m.down(); self.current_version=m.version-1
                self.history.append(("DOWN",m.version,m.desc,time.time()))
                rolled.append(m.version)
        return rolled
    def status(self):
        return {"current":self.current_version,"total":len(self.migrations),
                "pending":[m.version for m in self.migrations if m.version>self.current_version]}

if __name__ == "__main__":
    schema={"tables":{}}
    m=Migrator()
    m.add(1,"Create users table",
          lambda:schema["tables"].update({"users":["id","name","email"]}),
          lambda:schema["tables"].pop("users",None))
    m.add(2,"Add age column",
          lambda:schema["tables"]["users"].append("age"),
          lambda:schema["tables"]["users"].remove("age"))
    m.add(3,"Create orders table",
          lambda:schema["tables"].update({"orders":["id","user_id","amount"]}),
          lambda:schema["tables"].pop("orders",None))
    print(f"Status: {m.status()}")
    applied=m.migrate_up(); print(f"Applied: {applied}")
    print(f"Schema: {schema}")
    rolled=m.migrate_down(1); print(f"Rolled back: {rolled}")
    print(f"Schema: {schema}")
