import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime

class AlgorithmicTrader:
    def __init__(self, symbol, start_date, end_date, initial_capital=5000):
        self.symbol = symbol
        self.start_date = start_date
        self.end_date = end_date
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.data = None
        self.position = 0  
        self.shares_held = 0
        self.entry_price = 0
        self.trade_history = []
        
    def download_data(self):
        """Historical data download"""
        print(f"Downloading data for {self.symbol}...")
        self.data = yf.download(self.symbol, start=self.start_date, end=self.end_date)
        print("Download completed!")
        
    def clean_data(self):
        
       
        self.data = self.data[~self.data.index.duplicated(keep='first')]
        
      
        self.data.ffill(inplace=True)
        
        
        self.data.dropna(inplace=True)
        
    def calculate_moving_averages(self):
     
        self.data['MA50'] = self.data['Close'].rolling(window=50).mean()
        self.data['MA200'] = self.data['Close'].rolling(window=200).mean()
        
    def identify_golden_cross(self):
     
        self.data['Signal'] = 0  # Default: no signal
        
        # Golden Cross: MA50 crosses above MA200
        self.data.loc[self.data['MA50'] > self.data['MA200'], 'Signal'] = 1
        
        # Death Cross: MA50 crosses below MA200
        self.data.loc[self.data['MA50'] < self.data['MA200'], 'Signal'] = -1
        
    def simulate_trading(self):
 
        print("\n=== Starting Trading Simulation ===")
        
        for i in range(1, len(self.data)):
            current_date = self.data.index[i]
            
          
            current_price = float(self.data['Close'].iloc[i])
            signal = int(self.data['Signal'].iloc[i])
            
           
            if signal == 1 and self.position == 0:
                self.buy_stock(current_date, current_price)
                
         
            elif signal == -1 and self.position == 1:
                self.sell_stock(current_date, current_price)
                
       
        if self.position == 1:
            last_date = self.data.index[-1]
            last_price = float(self.data['Close'].iloc[-1])
            self.sell_stock(last_date, last_price, forced=True)
            
    def buy_stock(self, date, price):
   
    
        price = float(price)
        max_shares = int(self.capital // price)
        
        if max_shares > 0:
            self.shares_held = max_shares
            self.entry_price = price
            self.position = 1
            cost = max_shares * price
            self.capital -= cost
            
            trade = {
                'Date': date,
                'Action': 'BUY',
                'Shares': max_shares,
                'Price': price,
                'Cost': cost,
                'Capital_Remaining': self.capital
            }
            self.trade_history.append(trade)
            
            print(f"{date.date()}: Bought {max_shares} shares at ${price:.2f}")
            
    def sell_stock(self, date, price, forced=False):
 
        if self.shares_held > 0:
     
            price = float(price)
            revenue = self.shares_held * price
            self.capital += revenue
            profit_loss = revenue - (self.shares_held * self.entry_price)
            
            trade = {
                'Date': date,
                'Action': 'SELL' + (' (Forced)' if forced else ''),
                'Shares': self.shares_held,
                'Price': price,
                'Revenue': revenue,
                'Profit/Loss': profit_loss,
                'Capital_Remaining': self.capital
            }
            self.trade_history.append(trade)
            
            action_type = "Forced Sell" if forced else "Sold"
            print(f"{date.date()}: {action_type} {self.shares_held} shares at ${price:.2f}, P/L: ${profit_loss:.2f}")
            
       
            self.position = 0
            self.shares_held = 0
            self.entry_price = 0
            
    def evaluate_performance(self):
      
        print("\n" + "="*50)
        print("TRADING PERFORMANCE REPORT")
        print("="*50)
        
        print(f"Initial Capital: ${self.initial_capital:.2f}")
        print(f"Final Capital: ${self.capital:.2f}")
        
        total_return = self.capital - self.initial_capital
        return_percentage = (total_return / self.initial_capital) * 100
        
        print(f"Total Return: ${total_return:.2f}")
        print(f"Return Percentage: {return_percentage:.2f}%")
        
     
        profitable_trades = sum(1 for t in self.trade_history if t['Action'].startswith('SELL') and t.get('Profit/Loss', 0) > 0)
        total_trades = len([t for t in self.trade_history if t['Action'].startswith('SELL')])
        
        if total_trades > 0:
            win_rate = (profitable_trades / total_trades) * 100
            print(f"Win Rate: {win_rate:.1f}% ({profitable_trades}/{total_trades})")
       
        if self.trade_history:
            print("\nTrade History:")
            print("-"*80)
            for trade in self.trade_history:
                if trade['Action'].startswith('BUY'):
                    print(f"{trade['Date'].date()}: {trade['Action']} {trade['Shares']} @ ${trade['Price']:.2f}, Cost: ${trade['Cost']:.2f}, Remaining: ${trade['Capital_Remaining']:.2f}")
                else:
                    print(f"{trade['Date'].date()}: {trade['Action']} {trade['Shares']} @ ${trade['Price']:.2f}, Revenue: ${trade['Revenue']:.2f}, P/L: ${trade.get('Profit/Loss', 0):.2f}")
        
    def plot_results(self):
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(12, 6))
        plt.plot(self.data['Close'], label='Close Price', alpha=0.7)
        plt.plot(self.data['MA50'], label='50-Day MA', alpha=0.7)
        plt.plot(self.data['MA200'], label='200-Day MA', alpha=0.7)
        
   
        buy_dates = [t['Date'] for t in self.trade_history if t['Action'] == 'BUY']
        sell_dates = [t['Date'] for t in self.trade_history if 'SELL' in t['Action']]
        
        if buy_dates:
            buy_prices = []
            for date in buy_dates:
                if date in self.data.index:
                    buy_prices.append(float(self.data.loc[date, 'Close']))
            plt.scatter(buy_dates, buy_prices, color='green', marker='^', s=100, label='Buy Signal')
        
        if sell_dates:
            sell_prices = []
            for date in sell_dates:
                if date in self.data.index:
                    sell_prices.append(float(self.data.loc[date, 'Close']))
            plt.scatter(sell_dates, sell_prices, color='red', marker='v', s=100, label='Sell Signal')
        
        plt.title(f'{self.symbol} - Trading Strategy Results')
        plt.xlabel('Date')
        plt.ylabel('Price ($)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.show()


def main():

    trader = AlgorithmicTrader(
        symbol="AAPL",
        start_date="2018-01-01",
        end_date="2023-12-31",
        initial_capital=5000
    )
    

    trader.download_data()
    trader.clean_data()
    trader.calculate_moving_averages()
    trader.identify_golden_cross()
    trader.simulate_trading()
    trader.evaluate_performance()
    

    show_plot = input("\nDo you want to see the plot? (yes/no): ").lower()
    if show_plot in ['yes', 'y']:
        trader.plot_results()


if __name__ == "__main__":
    main()