# ─── Install packages (pehli baar sirf) ──────────────────────────────────────
# install.packages(c("tidyverse", "ggplot2", "corrplot", "ggcorrplot", "scales"))

library(tidyverse)
library(ggplot2)
library(corrplot)
library(ggcorrplot)
library(scales)

# ─── Load Data ────────────────────────────────────────────────────────────────
df <- read.csv("data/sample_data.csv")
cat("Data loaded:", nrow(df), "rows\n")
print(head(df))

# Output folder
dir.create("data/outputs/R_plots", recursive = TRUE, showWarnings = FALSE)

# ─── Plot 1: Top 10 States by Total IPC (2022) ───────────────────────────────
df_2022 <- df %>% filter(year == 2022)

p1 <- df_2022 %>%
  arrange(desc(total_ipc)) %>%
  ggplot(aes(x = reorder(state, total_ipc), y = total_ipc, fill = total_ipc)) +
  geom_col(show.legend = FALSE) +
  coord_flip() +
  scale_fill_gradient(low = "#85B7EB", high = "#1a56a0") +
  scale_y_continuous(labels = comma) +
  labs(
    title    = "Total IPC Cases by State (2022)",
    subtitle = "Source: NCRB Sample Data",
    x        = "State",
    y        = "Total IPC Cases"
  ) +
  theme_minimal(base_size = 13) +
  theme(plot.title = element_text(face = "bold"))

ggsave("data/outputs/R_plots/plot1_total_ipc_states.png", p1, width = 8, height = 5, dpi = 150)
cat("Plot 1 saved ✅\n")

# ─── Plot 2: Crime Category Comparison (Grouped Bar) ─────────────────────────
df_long <- df_2022 %>%
  select(state, murder, rape, robbery, kidnapping, cybercrime) %>%
  pivot_longer(-state, names_to = "crime_type", values_to = "cases")

p2 <- df_long %>%
  group_by(crime_type) %>%
  summarise(total = sum(cases)) %>%
  ggplot(aes(x = reorder(crime_type, total), y = total, fill = crime_type)) +
  geom_col(show.legend = FALSE) +
  coord_flip() +
  scale_y_continuous(labels = comma) +
  scale_fill_manual(values = c(
    murder     = "#d63b3b",
    rape       = "#e89c2f",
    robbery    = "#1a56a0",
    kidnapping = "#2e7d52",
    cybercrime = "#7b3fa0"
  )) +
  labs(
    title = "Total Cases by Crime Category (2022)",
    x     = "Crime Type",
    y     = "Number of Cases"
  ) +
  theme_minimal(base_size = 13) +
  theme(plot.title = element_text(face = "bold"))

ggsave("data/outputs/R_plots/plot2_crime_categories.png", p2, width = 8, height = 5, dpi = 150)
cat("Plot 2 saved ✅\n")

# ─── Plot 3: Correlation Matrix ───────────────────────────────────────────────
crime_cols <- df_2022 %>%
  select(murder, rape, robbery, kidnapping, dacoity, cybercrime, crimes_against_women, total_ipc)

corr_matrix <- cor(crime_cols)
cat("\nCorrelation Matrix:\n")
print(round(corr_matrix, 2))

p3 <- ggcorrplot(
  corr_matrix,
  method   = "circle",
  type     = "lower",
  lab      = TRUE,
  lab_size = 3,
  colors   = c("#d63b3b", "white", "#1a56a0"),
  title    = "Correlation Between Crime Categories"
) +
  theme(plot.title = element_text(face = "bold", size = 13))

ggsave("data/outputs/R_plots/plot3_correlation.png", p3, width = 8, height = 7, dpi = 150)
cat("Plot 3 saved ✅\n")

# ─── Plot 4: Year-wise Trend Line ─────────────────────────────────────────────
df_trend <- df %>%
  group_by(year) %>%
  summarise(
    total_ipc  = sum(total_ipc),
    murder     = sum(murder),
    cybercrime = sum(cybercrime),
    rape       = sum(rape)
  ) %>%
  pivot_longer(-year, names_to = "crime_type", values_to = "cases")

p4 <- df_trend %>%
  ggplot(aes(x = year, y = cases, color = crime_type, group = crime_type)) +
  geom_line(size = 1.2) +
  geom_point(size = 3) +
  scale_color_manual(values = c(
    total_ipc  = "#1a56a0",
    murder     = "#d63b3b",
    cybercrime = "#e89c2f",
    rape       = "#7b3fa0"
  )) +
  scale_y_continuous(labels = comma) +
  scale_x_continuous(breaks = c(2020, 2021, 2022)) +
  labs(
    title  = "Year-wise Crime Trend (2020–2022)",
    x      = "Year",
    y      = "Total Cases",
    color  = "Crime Type"
  ) +
  theme_minimal(base_size = 13) +
  theme(plot.title = element_text(face = "bold"))

ggsave("data/outputs/R_plots/plot4_yearly_trend.png", p4, width = 8, height = 5, dpi = 150)
cat("Plot 4 saved ✅\n")

# ─── Plot 5: State-wise Crimes Against Women ──────────────────────────────────
p5 <- df_2022 %>%
  arrange(desc(crimes_against_women)) %>%
  ggplot(aes(x = reorder(state, crimes_against_women),
             y = crimes_against_women,
             fill = crimes_against_women)) +
  geom_col(show.legend = FALSE) +
  coord_flip() +
  scale_fill_gradient(low = "#F4C0D1", high = "#993556") +
  scale_y_continuous(labels = comma) +
  labs(
    title    = "Crimes Against Women by State (2022)",
    subtitle = "Source: NCRB Sample Data",
    x        = "State",
    y        = "Number of Cases"
  ) +
  theme_minimal(base_size = 13) +
  theme(plot.title = element_text(face = "bold"))

ggsave("data/outputs/R_plots/plot5_crimes_against_women.png", p5, width = 8, height = 5, dpi = 150)
cat("Plot 5 saved ✅\n")

# ─── Hypothesis Test: Is UP significantly different? ─────────────────────────
cat("\n── Hypothesis Test (T-test) ──\n")
up_data    <- df %>% filter(state == "Uttar Pradesh") %>% pull(total_ipc)
other_data <- df %>% filter(state != "Uttar Pradesh") %>% pull(total_ipc)

t_result <- t.test(up_data, other_data)
cat("T-statistic:", round(t_result$statistic, 4), "\n")
cat("P-value    :", round(t_result$p.value, 4), "\n")
if (t_result$p.value < 0.05) {
  cat("Result: UP is SIGNIFICANTLY different from other states ✅\n")
} else {
  cat("Result: No significant difference\n")
}

# ─── Summary Statistics ───────────────────────────────────────────────────────
cat("\n── Summary Statistics (2022) ──\n")
summary_stats <- df_2022 %>%
  select(murder, rape, robbery, kidnapping, cybercrime, total_ipc) %>%
  summary()
print(summary_stats)

cat("\nAll R analysis done! Check data/outputs/R_plots/ folder ✅\n")