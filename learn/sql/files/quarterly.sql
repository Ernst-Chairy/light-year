-- Light-Year / Global-e Online Ltd. actual public quarterly disclosures.
-- Amounts USD thousands; source provenance is retained for every row.
-- Rebuild from the existing company-quarter.csv; no customer transactions or private data.
PRAGMA foreign_keys = ON;
BEGIN;
CREATE TABLE quarterly_reports (
  period TEXT PRIMARY KEY CHECK (period GLOB '[0-9][0-9][0-9][0-9]Q[1-4]'),
  revenue_usd_k INTEGER, cogs_usd_k INTEGER, gross_profit_usd_k INTEGER,
  release_period TEXT NOT NULL,
  comparative TEXT NOT NULL CHECK (comparative IN ('yes','no')),
  source_url TEXT NOT NULL
);
-- Source: career/cases/business-performance/company-quarter.csv
-- Source SHA-256: 7be8bacbb18d5143bd962a8c4c0559075ba5ebbf8ed8d6700033958068bbc14b
INSERT INTO quarterly_reports VALUES ('2022Q1', 76322, 49139, 27183, '2023Q1', 'yes', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-first-quarter-2023-results/');
INSERT INTO quarterly_reports VALUES ('2022Q2', 87305, 52954, 34351, '2023Q2', 'yes', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-second-quarter-2023-results/');
INSERT INTO quarterly_reports VALUES ('2022Q3', 105556, 64754, 40802, '2023Q3', 'yes', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-third-quarter-2023-results');
INSERT INTO quarterly_reports VALUES ('2022Q4', 139865, 84023, 55842, '2023Q4', 'yes', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-fourth-quarter-and-full-year-2023-results/');
INSERT INTO quarterly_reports VALUES ('2023Q1', 117631, 71755, 45876, '2023Q1', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-first-quarter-2023-results/');
INSERT INTO quarterly_reports VALUES ('2023Q2', 133309, 78419, 54890, '2023Q2', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-second-quarter-2023-results/');
INSERT INTO quarterly_reports VALUES ('2023Q3', 133605, 77089, 56516, '2023Q3', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-third-quarter-2023-results');
INSERT INTO quarterly_reports VALUES ('2023Q4', 185401, 109080, 76321, '2023Q4', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-fourth-quarter-and-full-year-2023-results/');
INSERT INTO quarterly_reports VALUES ('2024Q1', 145873, 82587, 63286, '2025Q1', 'yes', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-first-quarter-2025-results');
INSERT INTO quarterly_reports VALUES ('2024Q2', 168008, 90578, 77430, '2025Q2', 'yes', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-second-quarter-2025-results');
INSERT INTO quarterly_reports VALUES ('2024Q3', 175971, 95913, 80058, '2025Q3', 'yes', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-third-quarter-2025-results');
INSERT INTO quarterly_reports VALUES ('2024Q4', 262912, 144253, 118659, '2025Q4', 'yes', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-record-fourth-quarter-and-full-year-results');
INSERT INTO quarterly_reports VALUES ('2025Q1', 189882, 105798, 84084, '2025Q1', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-first-quarter-2025-results');
INSERT INTO quarterly_reports VALUES ('2025Q2', 214877, 117206, 97671, '2025Q2', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-second-quarter-2025-results');
INSERT INTO quarterly_reports VALUES ('2025Q3', 220779, 121133, 99646, '2025Q3', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-third-quarter-2025-results');
INSERT INTO quarterly_reports VALUES ('2025Q4', 336657, 181809, 154848, '2025Q4', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-reports-record-fourth-quarter-and-full-year-results');
INSERT INTO quarterly_reports VALUES ('2026Q1', 252086, 137206, 114880, '2026Q1', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-achieves-rule-50-again-meaningful-gmv-revenue-and');
INSERT INTO quarterly_reports VALUES ('2026Q2', 299000, 167127, 131873, '2026Q2', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-achieves-significant-gmv-revenue-and-profit-expansion/');
INSERT INTO quarterly_reports VALUES ('2026Q3', 314073, 180168, 133905, '2026Q3', 'no', 'https://investors.global-e.com/news-releases/news-release-details/global-e-continues-gmv-revenue-and-profit-growth-third-quarter');
COMMIT;
