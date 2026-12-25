"""Who sends what to whom: sequence diagrams."""
from plainfig import sequence


@sequence("cached-read", "Read through a cache", "The client asks the service for key 7. The service asks the cache. If the cache has the value, it answers at once. Otherwise the service reads the database and stores the value in the cache. Then the service answers the client.",
          "Only a miss reaches the database. Dashed arrows are answers. Time runs down, not to scale.", who=["Client", "Service", "Cache", "Database"], gap=190)
def _(s):
    s.start("Service")
    s.send("Client", "Service", "GET key 7")
    s.send("Service", "Cache", "get(7)")
    s.group("hit")
    s.send("Cache", "Service", "value", reply=True)
    s.other("miss")
    s.send("Cache", "Service", "nothing", reply=True)
    s.send("Service", "Database", "SELECT")
    s.send("Database", "Service", "row", reply=True)
    s.send("Service", "Cache", "set(7, value)")
    s.end()
    s.send("Service", "Client", "200 OK", reply=True)
    s.stop("Service")


@sequence("order-retry", "Retry with an idempotency key", "The client sends an order with key 41. The service stores the key and order 7 in the database. Then the connection is lost, so no answer reaches the client. "
          "After 2 s without an answer the client gives up. It waits 1 s and sends the same request with the same key. The service tries to store key 41 with a new order 8, but the database reports that the key already belongs to order 7. The service answers 201 Created, order 7.",
          "Both requests carry the same key, so the retry gets the stored order and makes no second one. Key and order are stored together, in one transaction. Dashed arrows are answers. Time runs down, not to scale. Illustrative values.",
          who=["Client", "Service", "Database"], gap=230)
def _(s):
    s.start("Service")
    s.send("Client", "Service", "POST /orders, key 41")
    s.send("Service", "Database", "insert key 41, order 7")
    s.send("Database", "Service", "stored", reply=True)
    s.note("Service", "connection lost")
    s.stop("Service")
    s.own("Client", "timeout after 2 s")
    s.later("1 s later")
    s.start("Service")
    s.send("Client", "Service", "POST /orders, key 41")
    s.send("Service", "Database", "insert key 41, order 8")
    s.send("Database", "Service", "key exists: order 7", reply=True)
    s.send("Service", "Client", "201 Created, order 7", reply=True)
    s.stop("Service")


@sequence("firmware-update", "Firmware update with a check", "The old firmware is in slot A of the flash. The host starts an update, and the bootloader erases slot B. For each block, the host sends the block, the bootloader programs it into slot B and acknowledges it. "
          "Then the host sends finish with the expected CRC. The bootloader reads slot B back and computes its CRC. If the CRC is correct, the bootloader marks slot B as valid, answers OK, resets and starts slot B. "
          "If the CRC is wrong, it answers with an error, and slot A stays active.",
          "The first frame repeats for every block n. The new firmware becomes active only after the check. A failed update leaves the old firmware in slot A untouched. Dashed arrows are answers. Time runs down, not to scale.",
          who=["Host", "Bootloader", "Flash"], gap=230)
def _(s):
    s.start("Bootloader")
    s.send("Host", "Bootloader", "start update")
    s.send("Bootloader", "Flash", "erase slot B")
    s.send("Flash", "Bootloader", "done", reply=True)
    s.send("Bootloader", "Host", "ready", reply=True)
    s.group("repeat")
    s.send("Host", "Bootloader", "block n")
    s.send("Bootloader", "Flash", "program block n")
    s.send("Flash", "Bootloader", "done", reply=True)
    s.send("Bootloader", "Host", "ack n", reply=True)
    s.end()
    s.send("Host", "Bootloader", "finish, expected CRC")
    s.send("Bootloader", "Flash", "read slot B")
    s.send("Flash", "Bootloader", "data", reply=True)
    s.own("Bootloader", "compute CRC")
    s.group("CRC OK")
    s.send("Bootloader", "Flash", "mark slot B valid")
    s.send("Flash", "Bootloader", "done", reply=True)
    s.send("Bootloader", "Host", "OK", reply=True)
    s.own("Bootloader", "reset, start slot B")
    s.other("CRC bad")
    s.send("Bootloader", "Host", "error", reply=True)
    s.note("Bootloader", "slot A stays active")
    s.stop("Bootloader")
    s.end()


@sequence("mutex", "Two tasks and one mutex", "Task A locks the mutex and starts to change the counter. Task B also calls lock, but the call does not return, so task B is blocked. Task A finishes and unlocks the mutex. "
          "Now the call of task B returns. Task B changes the counter and unlocks the mutex.",
          "Grey bars: the task holds the mutex. The two bars never overlap, so only one task at a time changes the counter. Dashed arrows are returns from lock(). Time runs down, not to scale.",
          who=["Task A", "Mutex", "Task B"], gap=200)
def _(s):
    s.send("Task A", "Mutex", "lock()")
    s.start("Task A")
    s.send("Mutex", "Task A", "locked", reply=True)
    s.own("Task A", "read counter")
    s.send("Task B", "Mutex", "lock()")
    s.note("Task B", "blocked")
    s.own("Task A", "write counter + 1")
    s.send("Task A", "Mutex", "unlock()")
    s.stop("Task A")
    s.start("Task B")
    s.send("Mutex", "Task B", "locked", reply=True)
    s.own("Task B", "read counter")
    s.own("Task B", "write counter + 1")
    s.send("Task B", "Mutex", "unlock()")
    s.stop("Task B")
