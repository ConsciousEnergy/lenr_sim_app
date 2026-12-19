export class ConsistencyCalculatorPage {
  constructor(page) {
    this.page = page;
  }

  async goto() {
    await this.page.goto('/consistency-calculator');
  }
}
