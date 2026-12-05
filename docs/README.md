# ploras — Product Specification

Product strategy · Requirements · Architecture · Data model · Delivery
roadmap

> This document is the product-strategy source. The normative implementation
> set is [`00`–`12`](#normative-documents). Where this document and the
> numbered documents disagree on implementation detail, the numbered
> documents govern.

## Normative documents

| #   | Document                                                                   | Governs                                              |
| --- | -------------------------------------------------------------------------- | ---------------------------------------------------- |
| 00  | [`00-overview.md`](00-overview.md)                                         | Product vision and scope                             |
| 01  | [`01-requirements.md`](01-requirements.md)                                 | Functional/non-functional requirements (`FR-`, `NFR-`) |
| 02  | [`02-features.md`](02-features.md)                                         | User-visible behaviour                               |
| 03  | [`03-user-stories.md`](03-user-stories.md)                                 | User goals and acceptance scenarios                  |
| 04  | [`04-architecture.md`](04-architecture.md)                                 | Package boundaries, pipeline layout                  |
| 05  | [`05-data-model.md`](05-data-model.md)                                     | Corpus, citation graph, data contracts               |
| 06  | [`06-api-specification.md`](06-api-specification.md)                       | CLI/script contracts (pipeline commands)             |
| 07  | [`07-ui-ux-design.md`](07-ui-ux-design.md)                                 | Landing site UX                                      |
| 08  | [`08-tech-stack.md`](08-tech-stack.md)                                     | Allowed technologies and dependency policy           |
| 09  | [`09-testing-strategy.md`](09-testing-strategy.md)                         | Test layers, acceptance criteria                     |
| 10  | [`10-implementation-plan.md`](10-implementation-plan.md)                   | Phased delivery plan                                 |
| 11  | [`11-deployment.md`](11-deployment.md)                                     | CI, GitHub Pages                                     |
| 12  | [`12-operations.md`](12-operations.md)                                     | Operations: pipeline runs, debugging, sharp edges    |

## Supplementary documents

| Document                                     | Covers                                                       |
| -------------------------------------------- | ------------------------------------------------------------ |
| [`publication/`](publication/)               | publication corpus (PDF/TEI/Markdown by year) + citation graph |
