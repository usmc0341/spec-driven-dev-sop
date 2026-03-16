# Ports and Adapters Pattern

| Field          | Value                                              |
|----------------|----------------------------------------------------|
| **Title**      | Ports and Adapters Pattern (Hexagonal Architecture)|
| **Owner**      | Engineering Lead                                   |
| **Author**     | SOP Working Group                                  |
| **Status**     | Active                                             |
| **Version**    | 1.0.0                                              |
| **Last Updated** | 2026-03-16                                       |
| **Purpose**    | Documented pattern for decoupling business logic from infrastructure concerns (databases, HTTP clients, message brokers) by defining abstract ports and injecting concrete adapters at runtime. |

---

## Problem

Business logic is coupled to infrastructure. Domain services directly import database ORMs, HTTP client libraries, cloud SDKs, or message broker clients. This coupling causes:

- **Untestable business logic** -- Unit testing a domain service requires standing up a database, mocking HTTP calls, or spinning up a message broker. Tests are slow, flaky, and test infrastructure behavior rather than business rules.
- **Difficult technology migration** -- Changing the database engine, switching cloud providers, or replacing an HTTP client requires modifying business logic code, risking regressions in business rules.
- **Unclear boundaries** -- Developers cannot determine where business logic ends and infrastructure begins. Infrastructure concerns (retry policies, connection pooling, serialization) leak into domain code.
- **Parallel development blocked** -- The team working on business logic cannot proceed until the infrastructure team has chosen and configured the database or external service client.

### Symptoms

- Domain service files import `sqlalchemy`, `httpx`, `boto3`, or similar infrastructure libraries directly.
- Unit tests require Docker containers or network access to run.
- Changing a database query requires modifying a file that also contains business rules.
- A technology migration plan estimates months of work because business logic is interleaved with infrastructure code.

---

## When to Use

Apply this pattern when:

1. The domain has non-trivial business rules that benefit from isolation (more than simple CRUD).
2. The application interacts with two or more infrastructure systems (database, external API, message broker, cache).
3. The team needs to unit-test business logic without infrastructure dependencies.
4. The architecture must support technology migration or multi-provider deployment.

For simple CRUD applications with no meaningful business logic, this pattern adds unnecessary abstraction. Use direct database access in those cases.

---

## Solution: Abstract Ports, Concrete Adapters

### Architecture Layers

```
┌─────────────────────────────────────────┐
│              Application Layer           │
│  (Use cases / service orchestration)     │
│  Depends on: Domain, Ports              │
├─────────────────────────────────────────┤
│              Domain Layer                │
│  (Entities, value objects, domain logic) │
│  Depends on: Nothing external           │
├─────────────────────────────────────────┤
│              Ports (Interfaces)          │
│  (Abstract definitions of external ops)  │
│  Depends on: Domain types only          │
├─────────────────────────────────────────┤
│              Adapters (Implementations)  │
│  (Concrete infrastructure code)          │
│  Depends on: Ports, infrastructure libs │
└─────────────────────────────────────────┘
```

### Domain Layer

Contains entities, value objects, domain events, and pure business logic. This layer has **zero** imports from infrastructure libraries. It defines the business rules and data structures.

```python
# domain/models.py
@dataclass
class Order:
    id: UUID
    customer_id: UUID
    items: list[OrderItem]
    status: OrderStatus

    def calculate_total(self) -> Decimal:
        return sum(item.price * item.quantity for item in self.items)

    def can_be_cancelled(self) -> bool:
        return self.status in (OrderStatus.PENDING, OrderStatus.CONFIRMED)
```

### Ports (Interfaces)

Ports are abstract interfaces (Python ABCs, Go interfaces, TypeScript interfaces, Java interfaces) that define the operations the domain needs from the outside world. Ports use domain types only -- never infrastructure types.

There are two kinds of ports:

**Inbound ports** (driving ports) -- Define how the outside world interacts with the domain. Typically implemented by the application layer.

```python
# ports/inbound.py
class OrderService(ABC):
    @abstractmethod
    def place_order(self, customer_id: UUID, items: list[OrderItem]) -> Order:
        ...

    @abstractmethod
    def cancel_order(self, order_id: UUID, actor_id: UUID) -> Order:
        ...
```

**Outbound ports** (driven ports) -- Define what the domain needs from infrastructure. Implemented by adapters.

```python
# ports/outbound.py
class OrderRepository(ABC):
    @abstractmethod
    def save(self, order: Order) -> None:
        ...

    @abstractmethod
    def find_by_id(self, order_id: UUID) -> Order | None:
        ...

class PaymentGateway(ABC):
    @abstractmethod
    def charge(self, customer_id: UUID, amount: Decimal) -> PaymentResult:
        ...

class EventPublisher(ABC):
    @abstractmethod
    def publish(self, event: DomainEvent) -> None:
        ...
```

### Adapters (Implementations)

Adapters are concrete implementations of outbound ports. Each adapter wraps a specific infrastructure library.

```python
# adapters/postgres_order_repository.py
class PostgresOrderRepository(OrderRepository):
    def __init__(self, session_factory: sessionmaker):
        self._session_factory = session_factory

    def save(self, order: Order) -> None:
        with self._session_factory() as session:
            db_order = self._to_db_model(order)
            session.merge(db_order)
            session.commit()

    def find_by_id(self, order_id: UUID) -> Order | None:
        with self._session_factory() as session:
            db_order = session.get(OrderModel, order_id)
            return self._to_domain(db_order) if db_order else None
```

```python
# adapters/stripe_payment_gateway.py
class StripePaymentGateway(PaymentGateway):
    def __init__(self, api_key: str):
        self._api_key = api_key

    def charge(self, customer_id: UUID, amount: Decimal) -> PaymentResult:
        response = stripe.Charge.create(
            amount=int(amount * 100),
            currency="usd",
            customer=str(customer_id),
            api_key=self._api_key,
        )
        return PaymentResult(
            success=response.status == "succeeded",
            transaction_id=response.id,
        )
```

### Application Layer

The application layer implements inbound ports by orchestrating domain logic and outbound ports. It depends on ports (abstractions), not adapters (implementations).

```python
# application/order_service_impl.py
class OrderServiceImpl(OrderService):
    def __init__(
        self,
        repo: OrderRepository,
        payment: PaymentGateway,
        events: EventPublisher,
    ):
        self._repo = repo
        self._payment = payment
        self._events = events

    def place_order(self, customer_id: UUID, items: list[OrderItem]) -> Order:
        order = Order(
            id=uuid4(),
            customer_id=customer_id,
            items=items,
            status=OrderStatus.PENDING,
        )
        result = self._payment.charge(customer_id, order.calculate_total())
        if not result.success:
            raise PaymentFailedError(result.transaction_id)
        order.status = OrderStatus.CONFIRMED
        self._repo.save(order)
        self._events.publish(OrderPlacedEvent(order_id=order.id))
        return order
```

---

## Dependency Injection Mechanism

Adapters are wired to ports at application startup -- the composition root. The composition root is the only place that knows about concrete adapter classes.

```python
# main.py (composition root)
def create_app() -> FastAPI:
    # Infrastructure setup
    engine = create_engine(settings.database_url)
    session_factory = sessionmaker(bind=engine)

    # Wire adapters to ports
    order_repo = PostgresOrderRepository(session_factory)
    payment_gateway = StripePaymentGateway(settings.stripe_api_key)
    event_publisher = RabbitMQEventPublisher(settings.rabbitmq_url)

    # Wire application services
    order_service = OrderServiceImpl(order_repo, payment_gateway, event_publisher)

    # Wire HTTP handlers
    app = FastAPI()
    app.include_router(create_order_router(order_service))
    return app
```

For frameworks with built-in DI containers (e.g., ASP.NET, Spring, FastAPI with `Depends`), register the port-to-adapter bindings in the container configuration.

---

## Testing Benefit

With ports and adapters, domain and application logic can be tested with in-memory fakes that implement the port interfaces:

```python
class InMemoryOrderRepository(OrderRepository):
    def __init__(self):
        self._orders: dict[UUID, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.id] = order

    def find_by_id(self, order_id: UUID) -> Order | None:
        return self._orders.get(order_id)

class StubPaymentGateway(PaymentGateway):
    def __init__(self, should_succeed: bool = True):
        self._should_succeed = should_succeed

    def charge(self, customer_id: UUID, amount: Decimal) -> PaymentResult:
        return PaymentResult(success=self._should_succeed, transaction_id="stub-txn")
```

These fakes run in-process, require no Docker containers, no network access, and no database. Tests execute in milliseconds and are fully deterministic.

---

## Directory Structure

```
src/
  domain/
    models.py          # Entities, value objects
    events.py          # Domain events
    exceptions.py      # Domain-specific errors
  ports/
    inbound.py         # Inbound port interfaces
    outbound.py        # Outbound port interfaces
  adapters/
    postgres_order_repository.py
    stripe_payment_gateway.py
    rabbitmq_event_publisher.py
  application/
    order_service_impl.py   # Use case orchestration
  main.py                   # Composition root
tests/
  unit/
    test_order.py           # Domain logic tests (no infra)
    test_order_service.py   # Application logic tests (with fakes)
  integration/
    test_postgres_order_repository.py  # Adapter tests (with real DB)
    test_stripe_payment_gateway.py     # Adapter tests (with sandbox)
```

---

## Test Requirements

1. **Domain isolation** -- Domain layer unit tests import zero infrastructure libraries. Verification: the test file's import section contains no infrastructure library imports (sqlalchemy, httpx, stripe, boto3, etc.).
2. **Application logic with fakes** -- Application service tests use in-memory fakes for all outbound ports. Tests run without network or database access. Verification: the test executes in < 100 ms and makes zero network calls.
3. **Adapter integration tests** -- Each adapter has integration tests that verify it correctly implements the port interface against the real infrastructure. Verification: adapter tests run against a real database/service (in CI, via Docker or sandbox) and pass.
4. **Port completeness** -- Every method on every outbound port interface has at least one adapter implementation. Verification: no abstract method is left unimplemented in any adapter class (the language's type checker or a test that instantiates the adapter catches this).
5. **No domain-to-infrastructure dependency** -- A dependency analysis (import graph tool or manual review) confirms the domain layer does not import from the adapters layer or any infrastructure library. Verification: the dependency graph shows domain depending only on stdlib and domain-internal modules.

---

## Related Documents

- [Contract-First Pattern](contract-first-pattern.md)
- [Sync Cycle Pattern](sync-cycle-pattern.md)
