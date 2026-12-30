# Wikipedia Lightpanda + Kasaro benchmark

Run: `2026-12-30T05:01:18.758664+00:00`
Pages: **100** (successful 100, failed 0)
HTTP requests/hops: **1078**

## Bandwidth and time totals (CDP estimates)

| Metric | Value |
|---|---:|
| Upload | 675,104 bytes (0.000675104 GB) |
| Download | 46,832,688 bytes (0.046832688 GB) |
| Total | 47,507,792 bytes (0.047507792 GB) |
| Elapsed time | 880.687 s |
| Sum of page times | 655.817 s |
| Sum of request durations | 662.260 s |
| Average page time | 6.558 s |
| Average request time | 0.614 s |

## Kasaro cost

Rate: **$0.30/GB**, where 1 GB = 1,000,000,000 bytes.

Variable proxy bandwidth only; excludes minimum top-up, credits, taxes, and Lightpanda/infrastructure charges.

Estimated cost from CDP bytes: **$0.0142523376**.
Estimated cost per successful page: **$0.0001425234**.
Estimated cost per 1,000 successful pages: **$0.1425**.

Actual invoice cost is not inferred from CDP. After Kasaro's reporting delay, export the run's uploaded/downloaded byte totals and rerun with `--report-only`.

## Measurement notes

- Upload bytes are estimates from the CDP request line, headers, and available POST data; HTTP/2 framing, TLS records, and connection overhead are not visible.
- Download bytes use `Network.loadingFinished.encodedDataLength` when available, with documented fallbacks for older Lightpanda/CDP implementations.
- Kasaro bills uploaded + downloaded upstream bytes, including encrypted TLS traffic; its console is authoritative.
- Fresh contexts and disabled cache are requested for a cold-load measurement. Definitive requestServedFromCache hits are excluded from network/cost totals; other cache flags are retained in request rows.

## Per-page results

| # | URL | Status | Requests | Upload bytes | Download bytes | Total bytes | Page seconds | Est. cost USD |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | https://en.wikipedia.org/wiki/Python_%28programming_language%29 | 200 | 10 | 6,549 | 477,320 | 483,869 | 7.469 | 0.0001451607 |
| 2 | https://en.wikipedia.org/wiki/Wikipedia | 200 | 10 | 6,463 | 688,637 | 695,100 | 4.594 | 0.0002085300 |
| 3 | https://en.wikipedia.org/wiki/World_Wide_Web | 200 | 10 | 6,357 | 431,298 | 437,655 | 5.235 | 0.0001312965 |
| 4 | https://en.wikipedia.org/wiki/Internet | 200 | 11 | 6,594 | 508,272 | 514,866 | 6.140 | 0.0001544598 |
| 5 | https://en.wikipedia.org/wiki/World_Wide_Web_Consortium | 200 | 10 | 6,452 | 386,744 | 393,196 | 11.969 | 0.0001179588 |
| 6 | https://en.wikipedia.org/wiki/Hypertext_Transfer_Protocol | 200 | 10 | 6,529 | 416,878 | 423,407 | 4.766 | 0.0001270221 |
| 7 | https://en.wikipedia.org/wiki/Uniform_Resource_Locator | 200 | 10 | 6,481 | 364,846 | 371,327 | 4.172 | 0.0001113981 |
| 8 | https://en.wikipedia.org/wiki/Web_browser | 200 | 10 | 6,441 | 389,598 | 396,039 | 4.219 | 0.0001188117 |
| 9 | https://en.wikipedia.org/wiki/Web_server | 200 | 10 | 6,437 | 408,524 | 414,961 | 4.266 | 0.0001244883 |
| 10 | https://en.wikipedia.org/wiki/Search_engine | 200 | 10 | 6,442 | 408,550 | 414,992 | 4.328 | 0.0001244976 |
| 11 | https://en.wikipedia.org/wiki/Web_scraping | 200 | 11 | 6,670 | 423,560 | 430,230 | 9.141 | 0.0001290690 |
| 12 | https://en.wikipedia.org/wiki/Web_crawler | 200 | 17 | 9,765 | 910,430 | 920,195 | 3.891 | 0.0002760585 |
| 13 | https://en.wikipedia.org/wiki/Headless_browser | 200 | 11 | 6,651 | 341,705 | 348,356 | 3.781 | 0.0001045068 |
| 14 | https://en.wikipedia.org/wiki/Google_Chrome | 200 | 11 | 6,687 | 615,764 | 622,451 | 3.813 | 0.0001867353 |
| 15 | https://en.wikipedia.org/wiki/Playwright | 200 | 11 | 6,623 | 364,010 | 370,633 | 3.500 | 0.0001111899 |
| 16 | https://en.wikipedia.org/wiki/Proxy_server | 200 | 11 | 6,680 | 432,204 | 438,884 | 4.109 | 0.0001316652 |
| 17 | https://en.wikipedia.org/wiki/Residential_proxy | 200 | 11 | 6,754 | 459,789 | 466,543 | 3.922 | 0.0001399629 |
| 18 | https://en.wikipedia.org/wiki/Bandwidth | 200 | 11 | 6,598 | 387,841 | 394,439 | 4.063 | 0.0001183317 |
| 19 | https://en.wikipedia.org/wiki/Data_compression | 200 | 11 | 6,714 | 484,737 | 491,451 | 6.266 | 0.0001474353 |
| 20 | https://en.wikipedia.org/wiki/Hypertext_Markup_Language | 200 | 11 | 6,764 | 502,344 | 509,108 | 4.375 | 0.0001527324 |
| 21 | https://en.wikipedia.org/wiki/Cascading_Style_Sheets | 200 | 10 | 6,413 | 427,253 | 433,666 | 22.922 | 0.0001300998 |
| 22 | https://en.wikipedia.org/wiki/JavaScript | 200 | 10 | 6,345 | 431,811 | 438,156 | 5.875 | 0.0001314468 |
| 23 | https://en.wikipedia.org/wiki/Document_Object_Model | 200 | 10 | 6,388 | 366,113 | 372,501 | 4.500 | 0.0001117503 |
| 24 | https://en.wikipedia.org/wiki/Representational_State_Transfer | 200 | 10 | 6,383 | 350,382 | 356,765 | 4.547 | 0.0001070295 |
| 25 | https://en.wikipedia.org/wiki/Application_programming_interface | 200 | 10 | 6,389 | 386,919 | 393,308 | 11.547 | 0.0001179924 |
| 26 | https://en.wikipedia.org/wiki/JSON | 200 | 10 | 6,256 | 393,997 | 400,253 | 5.219 | 0.0001200759 |
| 27 | https://en.wikipedia.org/wiki/Markdown | 200 | 10 | 6,263 | 372,415 | 378,678 | 5.406 | 0.0001136034 |
| 28 | https://en.wikipedia.org/wiki/Beautiful_Soup | 200 | 10 | 6,246 | 323,000 | 329,246 | 5.078 | 0.0000987738 |
| 29 | https://en.wikipedia.org/wiki/Python_Package_Index | 200 | 10 | 6,327 | 336,151 | 342,478 | 5.485 | 0.0001027434 |
| 30 | https://en.wikipedia.org/wiki/Virtual_environment | 200 | 10 | 6,309 | 329,523 | 335,832 | 4.797 | 0.0001007496 |
| 31 | https://en.wikipedia.org/wiki/Docker_%28software%29 | 200 | 10 | 6,572 | 377,100 | 383,672 | 7.406 | 0.0001151016 |
| 32 | https://en.wikipedia.org/wiki/FastAPI | 200 | 10 | 6,438 | 349,978 | 356,416 | 3.453 | 0.0001069248 |
| 33 | https://en.wikipedia.org/wiki/Uvicorn | 200 | 10 | 6,471 | 350,193 | 356,664 | 3.500 | 0.0001069992 |
| 34 | https://en.wikipedia.org/wiki/Asynchronous_I%2FO | 200 | 10 | 6,519 | 347,821 | 354,340 | 4.172 | 0.0001063020 |
| 35 | https://en.wikipedia.org/wiki/Concurrency_%28computer_science%29 | 200 | 10 | 6,679 | 376,068 | 382,747 | 3.594 | 0.0001148241 |
| 36 | https://en.wikipedia.org/wiki/Thread_%28computing%29 | 200 | 10 | 6,561 | 369,034 | 375,595 | 3.375 | 0.0001126785 |
| 37 | https://en.wikipedia.org/wiki/Network_packet | 200 | 10 | 6,463 | 337,840 | 344,303 | 3.391 | 0.0001032909 |
| 38 | https://en.wikipedia.org/wiki/Transmission_Control_Protocol | 200 | 10 | 6,627 | 434,383 | 441,010 | 13.140 | 0.0001323030 |
| 39 | https://en.wikipedia.org/wiki/Internet_Protocol | 200 | 10 | 6,516 | 363,197 | 369,713 | 12.719 | 0.0001109139 |
| 40 | https://en.wikipedia.org/wiki/Transport_Layer_Security | 200 | 16 | 9,918 | 989,674 | 999,592 | 5.187 | 0.0002998776 |
| 41 | https://en.wikipedia.org/wiki/Hypertext_Transfer_Protocol_Secure | 200 | 10 | 6,565 | 396,564 | 403,129 | 10.109 | 0.0001209387 |
| 42 | https://en.wikipedia.org/wiki/HTTP_cookie | 200 | 10 | 6,363 | 423,999 | 430,362 | 7.890 | 0.0001291086 |
| 43 | https://en.wikipedia.org/wiki/HTTP/2 | 200 | 10 | 6,273 | 377,888 | 384,161 | 10.765 | 0.0001152483 |
| 44 | https://en.wikipedia.org/wiki/Cache_%28computing%29 | 200 | 10 | 6,434 | 362,109 | 368,543 | 8.156 | 0.0001105629 |
| 45 | https://en.wikipedia.org/wiki/Content_delivery_network | 200 | 10 | 6,464 | 385,516 | 391,980 | 8.219 | 0.0001175940 |
| 46 | https://en.wikipedia.org/wiki/Domain_Name_System | 200 | 10 | 6,430 | 409,930 | 416,360 | 7.735 | 0.0001249080 |
| 47 | https://en.wikipedia.org/wiki/IP_address | 200 | 10 | 6,317 | 380,813 | 387,130 | 7.922 | 0.0001161390 |
| 48 | https://en.wikipedia.org/wiki/Router_%28computing%29 | 200 | 10 | 6,425 | 381,240 | 387,665 | 7.141 | 0.0001162995 |
| 49 | https://en.wikipedia.org/wiki/Firewall_%28computing%29 | 200 | 10 | 6,443 | 367,325 | 373,768 | 7.360 | 0.0001121304 |
| 50 | https://en.wikipedia.org/wiki/Virtual_private_network | 200 | 10 | 6,434 | 387,031 | 393,465 | 7.360 | 0.0001180395 |
| 51 | https://en.wikipedia.org/wiki/Cloud_computing | 200 | 10 | 6,314 | 416,007 | 422,321 | 10.063 | 0.0001266963 |
| 52 | https://en.wikipedia.org/wiki/Serverless_computing | 200 | 10 | 6,351 | 347,911 | 354,262 | 6.578 | 0.0001062786 |
| 53 | https://en.wikipedia.org/wiki/Graphical_user_interface | 200 | 10 | 6,500 | 382,005 | 388,505 | 7.875 | 0.0001165515 |
| 54 | https://en.wikipedia.org/wiki/Command-line_interface | 200 | 10 | 6,397 | 414,263 | 420,660 | 4.906 | 0.0001261980 |
| 55 | https://en.wikipedia.org/wiki/Operating_system | 200 | 10 | 6,355 | 425,208 | 431,563 | 6.797 | 0.0001294689 |
| 56 | https://en.wikipedia.org/wiki/Linux | 200 | 10 | 6,281 | 475,021 | 481,302 | 5.218 | 0.0001443906 |
| 57 | https://en.wikipedia.org/wiki/Unix | 200 | 10 | 6,177 | 398,895 | 405,072 | 4.047 | 0.0001215216 |
| 58 | https://en.wikipedia.org/wiki/macOS | 200 | 11 | 6,754 | 517,045 | 523,799 | 6.141 | 0.0001571397 |
| 59 | https://en.wikipedia.org/wiki/Microsoft_Windows | 200 | 10 | 6,318 | 456,887 | 463,205 | 4.718 | 0.0001389615 |
| 60 | https://en.wikipedia.org/wiki/Android_%28operating_system%29 | 200 | 10 | 6,435 | 670,088 | 676,523 | 5.281 | 0.0002029569 |
| 61 | https://en.wikipedia.org/wiki/iOS | 200 | 11 | 6,746 | 476,716 | 483,462 | 9.688 | 0.0001450386 |
| 62 | https://en.wikipedia.org/wiki/Central_processing_unit | 200 | 10 | 6,378 | 437,307 | 443,685 | 4.453 | 0.0001331055 |
| 63 | https://en.wikipedia.org/wiki/Random-access_memory | 200 | 16 | 9,501 | 899,154 | 908,655 | 5.828 | 0.0002725965 |
| 64 | https://en.wikipedia.org/wiki/Read-only_memory | 200 | 10 | 6,374 | 400,893 | 407,267 | 4.219 | 0.0001221801 |
| 65 | https://en.wikipedia.org/wiki/Solid-state_drive | 200 | 10 | 6,376 | 469,489 | 475,865 | 4.437 | 0.0001427595 |
| 66 | https://en.wikipedia.org/wiki/Hard_disk_drive | 200 | 10 | 6,323 | 493,377 | 499,700 | 8.141 | 0.0001499100 |
| 67 | https://en.wikipedia.org/wiki/Computer_network | 200 | 10 | 6,326 | 445,325 | 451,651 | 4.250 | 0.0001354953 |
| 68 | https://en.wikipedia.org/wiki/Local_area_network | 200 | 10 | 6,333 | 375,926 | 382,259 | 4.375 | 0.0001146777 |
| 69 | https://en.wikipedia.org/wiki/Wide_area_network | 200 | 10 | 6,324 | 355,095 | 361,419 | 5.281 | 0.0001084257 |
| 70 | https://en.wikipedia.org/wiki/Wireless_network | 200 | 10 | 6,315 | 367,103 | 373,418 | 9.329 | 0.0001120254 |
| 71 | https://en.wikipedia.org/wiki/Bluetooth | 200 | 10 | 6,204 | 458,952 | 465,156 | 8.000 | 0.0001395468 |
| 72 | https://en.wikipedia.org/wiki/Wi-Fi | 200 | 10 | 6,168 | 469,027 | 475,195 | 3.828 | 0.0001425585 |
| 73 | https://en.wikipedia.org/wiki/Ethernet | 200 | 10 | 6,195 | 406,999 | 413,194 | 4.062 | 0.0001239582 |
| 74 | https://en.wikipedia.org/wiki/Fiber-optic_communication | 200 | 10 | 6,348 | 427,659 | 434,007 | 27.984 | 0.0001302021 |
| 75 | https://en.wikipedia.org/wiki/Satellite_internet | 200 | 10 | 6,346 | 400,234 | 406,580 | 4.656 | 0.0001219740 |
| 76 | https://en.wikipedia.org/wiki/Mobile_network | 200 | 16 | 9,336 | 856,171 | 865,507 | 6.282 | 0.0002596521 |
| 77 | https://en.wikipedia.org/wiki/5G | 200 | 10 | 6,141 | 426,282 | 432,423 | 4.547 | 0.0001297269 |
| 78 | https://en.wikipedia.org/wiki/Artificial_intelligence | 200 | 10 | 6,399 | 686,264 | 692,663 | 7.406 | 0.0002077989 |
| 79 | https://en.wikipedia.org/wiki/Machine_learning | 200 | 16 | 9,437 | 983,740 | 993,177 | 7.297 | 0.0002979531 |
| 80 | https://en.wikipedia.org/wiki/Deep_learning | 200 | 16 | 9,392 | 1,005,417 | 1,014,809 | 5.390 | 0.0003044427 |
| 81 | https://en.wikipedia.org/wiki/Natural_language_processing | 200 | 17 | 9,928 | 930,800 | 940,728 | 11.140 | 0.0002822184 |
| 82 | https://en.wikipedia.org/wiki/Large_language_model | 200 | 17 | 9,823 | 1,035,041 | 1,044,864 | 6.032 | 0.0003134592 |
| 83 | https://en.wikipedia.org/wiki/Retrieval-augmented_generation | 200 | 10 | 6,441 | 364,449 | 370,890 | 18.250 | 0.0001112670 |
| 84 | https://en.wikipedia.org/wiki/Data_science | 200 | 10 | 6,300 | 367,643 | 373,943 | 4.719 | 0.0001121829 |
| 85 | https://en.wikipedia.org/wiki/Database | 200 | 11 | 6,607 | 475,736 | 482,343 | 4.531 | 0.0001447029 |
| 86 | https://en.wikipedia.org/wiki/Structured_Query_Language | 200 | 16 | 9,379 | 874,505 | 883,884 | 8.204 | 0.0002651652 |
| 87 | https://en.wikipedia.org/wiki/NoSQL | 200 | 10 | 6,250 | 367,369 | 373,619 | 4.469 | 0.0001120857 |
| 88 | https://en.wikipedia.org/wiki/Data_visualization | 200 | 11 | 6,773 | 466,321 | 473,094 | 5.172 | 0.0001419282 |
| 89 | https://en.wikipedia.org/wiki/Algorithm | 200 | 17 | 9,676 | 940,121 | 949,797 | 7.140 | 0.0002849391 |
| 90 | https://en.wikipedia.org/wiki/Data_structure | 200 | 10 | 6,297 | 359,298 | 365,595 | 5.469 | 0.0001096785 |
| 91 | https://en.wikipedia.org/wiki/Computer_program | 200 | 10 | 6,349 | 440,202 | 446,551 | 8.672 | 0.0001339653 |
| 92 | https://en.wikipedia.org/wiki/Software_development | 200 | 10 | 6,404 | 386,003 | 392,407 | 4.140 | 0.0001177221 |
| 93 | https://en.wikipedia.org/wiki/Open-source_software | 200 | 10 | 6,499 | 435,457 | 441,956 | 5.344 | 0.0001325868 |
| 94 | https://en.wikipedia.org/wiki/Free_and_open-source_software | 200 | 10 | 6,580 | 441,688 | 448,268 | 4.781 | 0.0001344804 |
| 95 | https://en.wikipedia.org/wiki/Git | 200 | 10 | 6,311 | 411,741 | 418,052 | 4.688 | 0.0001254156 |
| 96 | https://en.wikipedia.org/wiki/GitHub | 200 | 10 | 6,275 | 431,298 | 437,573 | 4.141 | 0.0001312719 |
| 97 | https://en.wikipedia.org/wiki/Version_control | 200 | 10 | 6,359 | 376,983 | 383,342 | 11.453 | 0.0001150026 |
| 98 | https://en.wikipedia.org/wiki/Continuous_integration | 200 | 10 | 6,401 | 358,696 | 365,097 | 4.828 | 0.0001095291 |
| 99 | https://en.wikipedia.org/wiki/Continuous_delivery | 200 | 10 | 6,374 | 357,394 | 363,768 | 4.578 | 0.0001091304 |
| 100 | https://en.wikipedia.org/wiki/DevOps | 200 | 10 | 6,352 | 379,165 | 385,517 | 5.000 | 0.0001156551 |

Detailed per-HTTP-request data: `requests.csv`, `requests.jsonl`, and `report.json`.
Human-readable console/file log: `run.log`.
