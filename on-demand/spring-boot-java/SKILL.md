---
name: spring-boot-java
description: "Arsitektur microservices Java Spring Boot, dependency injection."
---

# ☕ Spring Boot Enterprise Java Architecture

Modul keahlian khusus ini membekali agen AI Antigravity dengan pengetahuan arsitektur tingkat enterprise untuk perancangan, pengembangan, dan pemeliharaan backend Java modern berbasis framework Spring Boot 3+ (Java 17/21).

## ## Deskripsi
Spring Boot menyederhanakan ekosistem Spring Framework melalui auto-configuration, starter dependencies, dan embedded servlet container (Tomcat/Jetty). Keahlian ini mencakup perancangan arsitektur microservices terdistribusi, penerapan Inversion of Control (IoC) dan Dependency Injection, orkestrasi persistensi data dengan Spring Data JPA dan Hibernate, proteksi keamanan tingkat tinggi dengan Spring Security, serta observabilitas produksi via Spring Boot Actuator dan Micrometer.

## ## Kapan Menggunakan
- Membangun sistem perbankan, e-commerce, atau enterprise ERP dengan standar keandalan, skalabilitas, dan transaksi ACID ketat.
- Merancang ekosistem microservices dengan komunikasi synchronous (REST/gRPC) maupun asynchronous (Kafka, RabbitMQ).
- Mengintegrasikan persistensi multi-database relasional (PostgreSQL, Oracle, MySQL) dengan pemetaan entity-relationship yang kompleks.
- Menerapkan arsitektur keamanan tingkat lanjut berbasis OAuth2 Resource Server, OpenID Connect (OIDC), atau stateless JWT.
- Mengonfigurasi telemetri produksi, health checks liveness/readiness untuk orkestrasi Kubernetes via Actuator.

## ## Prosedur

### 1. Inisialisasi Proyek & Struktur Arsitektur Hexagonal / Layered
- Gunakan Spring Initializr (Maven atau Gradle, Java 17/21 LTS, Spring Boot 3.x).
- Struktur direktori berbasis domain:
  - `com.daffa.app.config/` (SecurityConfig, OpenApiConfig, DataSourceConfig)
  - `com.daffa.app.controller/` (REST Controllers, Global Exception Handler)
  - `com.daffa.app.dto/` (Request/Response DTOs record types)
  - `com.daffa.app.model/` (JPA `@Entity` declarations)
  - `com.daffa.app.repository/` (Spring Data JPA Repositories)
  - `com.daffa.app.service/` (Interface & Implementation logika bisnis)

### 2. Dependency Injection & Komponen Inti
- Gunakan **Constructor Injection** (lebih disukai daripada `@Autowired` field injection) untuk immutability dan kemudahan testing:
  ```java
  @Service
  @RequiredArgsConstructor // Lombok atau konstruktor eksplisit
  public class OrderServiceImpl implements OrderService {
      private final OrderRepository orderRepository;
      private final PaymentClient paymentClient;

      @Transactional
      public OrderResponse createOrder(OrderRequest request) {
          // Logika bisnis transaksional
      }
  }
  ```

### 3. Persistensi Data dengan Spring Data JPA & Hibernate
- Deklarasikan entity dengan indexing dan lazy fetching:
  ```java
  @Entity
  @Table(name = "customers", indexes = {@Index(name = "idx_cust_email", columnList = "email")})
  public class Customer {
      @Id
      @GeneratedValue(strategy = GenerationType.IDENTITY)
      private Long id;

      @OneToMany(mappedBy = "customer", fetch = FetchType.LAZY, cascade = CascadeType.ALL)
      private List<Order> orders = new ArrayList<>();
  }
  ```
- Hindari masalah N+1 queries dengan `@EntityGraph` atau JPQL `@Query` dengan `JOIN FETCH`.
- Gunakan migrasi skema database terkelola seperti Flyway atau Liquibase.

### 4. Keamanan dengan Spring Security & JWT
- Konfigurasikan `SecurityFilterChain` tanpa state (stateless session):
  ```java
  @Configuration
  @EnableWebSecurity
  public class SecurityConfig {
      @Bean
      public SecurityFilterChain filterChain(HttpSecurity http, JwtAuthFilter jwtFilter) throws Exception {
          return http
              .csrf(AbstractHttpConfigurer::disable)
              .sessionManagement(s -> s.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
              .authorizeHttpRequests(auth -> auth
                  .requestMatchers("/api/v1/auth/**", "/actuator/health").permitAll()
                  .anyRequest().authenticated()
              )
              .addFilterBefore(jwtFilter, UsernamePasswordAuthenticationFilter.class)
              .build();
      }
  }
  ```

### 5. Observabilitas & Actuator Monitoring
- Tambahkan dependensi `spring-boot-starter-actuator` dan `micrometer-registry-prometheus`.
- Konfigurasi `application.yml` untuk mengekspos endpoint pemantauan:
  ```yaml
  management:
    endpoints:
      web:
        exposure:
          include: health, info, metrics, prometheus
    endpoint:
      health:
        show-details: when_authorized
  ```

## ## Best Practices
1. **Gunakan Java Records untuk DTO:** Java 17+ `record` sangat ideal untuk DTO karena immutable, ringkas, dan bebas boilerplate getter/equals/hashCode.
2. **Global Exception Handling Terpusat:** Gunakan `@RestControllerAdvice` dan `@ExceptionHandler` untuk menangkap exceptions dan mengembalikan struktur `ProblemDetail` (RFC 7807).
3. **Optimasi Transaksi:** Beri anotasi `@Transactional(readOnly = true)` pada query baca untuk menonaktifkan dirty-checking Hibernate dan mengoptimalkan koneksi database.
4. **Validasi Input:** Gunakan anotasi `jakarta.validation` (`@NotNull`, `@NotBlank`, `@Size`, `@Email`) pada DTO dan `@Valid` pada parameter controller.
5. **Gunakan Virtual Threads (Java 21):** Aktifkan `spring.threads.virtual.enabled=true` untuk meningkatkan throughput I/O server secara masif tanpa membebani thread pool platform OS.

## ## Referensi Tools
- **Build Tools:** Maven (`./mvnw spring-boot:run`), Gradle (`./gradlew bootRun`).
- **Database & Migration:** Flyway, Liquibase, Testcontainers (untuk integration testing dengan DB nyata).
- **Quality & Profiling:** SonarQube, JProfiler, VisualVM, Spring Cloud Config, Eureka/Consul.
