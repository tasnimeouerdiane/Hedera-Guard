// DemoContract.sol
pragma solidity ^0.8.0;

contract DemoContract {
    uint public balance;

    function deposit() public payable {
        balance += msg.value;
    }

    function withdraw(uint amount) public {
        require(balance >= amount, "Not enough funds");
        (bool success,) = msg.sender.call{value: amount}("");
        require(success, "Transfer failed");
        balance -= amount;
    }
}
