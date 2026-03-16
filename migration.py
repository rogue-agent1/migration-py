class Migration:
    def __init__(s, version, description, up_sql, down_sql):
        s.version=version;s.description=description;s.up_sql=up_sql;s.down_sql=down_sql
class MigrationEngine:
    def __init__(s): s.migrations=[];s.applied=[];s.current_version=0;s.log=[]
    def add(s, migration): s.migrations.append(migration);s.migrations.sort(key=lambda m:m.version)
    def migrate(s, target=None):
        if target is None: target = s.migrations[-1].version if s.migrations else 0
        while s.current_version < target:
            m = next((m for m in s.migrations if m.version == s.current_version + 1), None)
            if not m: break
            s.log.append(f"UP {m.version}: {m.description} -- {m.up_sql}")
            s.applied.append(m); s.current_version = m.version
        while s.current_version > target:
            m = s.applied.pop()
            s.log.append(f"DOWN {m.version}: {m.description} -- {m.down_sql}")
            s.current_version = m.version - 1
    def status(s):
        pending = [m for m in s.migrations if m.version > s.current_version]
        return {"current": s.current_version, "applied": len(s.applied), "pending": len(pending)}
def demo():
    engine = MigrationEngine()
    engine.add(Migration(1, "Create users", "CREATE TABLE users", "DROP TABLE users"))
    engine.add(Migration(2, "Add email", "ALTER TABLE users ADD email", "ALTER TABLE users DROP email"))
    engine.add(Migration(3, "Create posts", "CREATE TABLE posts", "DROP TABLE posts"))
    engine.migrate()
    print(f"Status: {engine.status()}")
    for entry in engine.log: print(f"  {entry}")
    engine.migrate(target=1)
    print(f"After rollback: {engine.status()}")
if __name__ == "__main__": demo()
