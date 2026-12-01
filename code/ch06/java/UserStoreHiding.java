// Chapter 6, §6.2.1 (The Modularity Principle) — information hiding.
// The same UserStore interface with two different secrets; the caller never changes.
// Run: java -ea UserStoreHiding.java
import java.io.IOException;
import java.io.UncheckedIOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;

public class UserStoreHiding {
  public static void main(String[] args) throws IOException {
    Path dir = Files.createTempDirectory("userstore");
    Path file = dir.resolve("users.properties");

    for (UserStore store : List.of(new FileUserStore(file), new MemoryUserStore())) {
      store.save(new User("u7", "Kati"));          // the identical caller, untouched
      System.out.println(store.find("u7").name()); // Kati
      if (store.find("nobody") != null) throw new AssertionError("unknown id → null");
    }

    Files.deleteIfExists(file);                    // cleanup
    Files.deleteIfExists(dir);
    System.out.println("both versions satisfy the same caller: OK");
  }
}

interface UserStore {                          // the promise, spelled out as a type
  User find(String id);                        // null for an unknown id
  void save(User record);
}
record User(String id, String name) {}

// the secret: one properties file of all users (Java has no built-in JSON)
record FileUserStore(Path file) implements UserStore {
  public User find(String id) {
    String name = load().getProperty(id);
    return name == null ? null : new User(id, name);
  }
  public void save(User record) {
    Properties users = load();
    users.setProperty(record.id(), record.name());
    try (var out = Files.newOutputStream(file)) { users.store(out, null); }
    catch (IOException e) { throw new UncheckedIOException(e); }
  }
  private Properties load() {
    Properties users = new Properties();       // no file yet: no users yet
    if (Files.exists(file)) {
      try (var in = Files.newInputStream(file)) { users.load(in); }
      catch (IOException e) { throw new UncheckedIOException(e); }
    }
    return users;
  }
}

class MemoryUserStore implements UserStore {   // the new secret: an in-memory table
  private final Map<String, User> records = new HashMap<>();
  public User find(String id) { return records.get(id); }
  public void save(User record) { records.put(record.id(), record); }
}
