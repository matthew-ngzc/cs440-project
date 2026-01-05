# Innamark: Whitespace Replacement Information Hiding Method

This repository contains the resources for the CS440 Foundations of Cybersecurity project, on the research into whitespace replacement techniques.

1. ```Innamark_A_Whitespace_Replacement_information-Hiding_Method.pdf``` : the original research paper on Innamark
2. ```cs440 presentation.pdf``` : our presentation slides summarising the paper
3. ```innamark.py``` : a proof of concept (PoC) on how the method works.


The replacement technique essentially utilises the different types of whitespaces that look visually indistinguishable from the normal whitespace, so humans cannot detect them, to hide data in plain sight, not so much of it being inaccessible by others, but people not realising they even need to look.
![alt text](images/image-4.png)

Based on how many similar whitepaces there are, 1 will be used for a separator, and the rest used to represent numbers. For example if there are 5 similar white spaces, we will use base 4 encoding. 
![alt text](images/image.png)

Innamark can also support additional things like encryption, mode etc based on the flags, but that was not included in the PoC for simplicity. 
![alt text](images/image-3.png)

# Pros:
- imperceptibility : the ability to avoid detection through various methods like jaro-winkler similarity, character count, caret navigation and file size. Of all, it only did not perform well for file size as the new characters take up more space than the original, however not exactly sure why this is the case since they should all be using the same type of character encoding
- robustness: measured through usage and modification, where the text had its medium changed

# Cons:
- poor capacity : we are only replacing the whitespaces, so that is the capacity limit, furthermore we are using a smaller base to encode


# Summary:
Every method has its own pros and cons, it is always a tradeoff between capacity, imperceptibility and robustness. Choose the method that works best for your needs
![alt text](images/image-1.png)

Link to original github: https://github.com/FraunhoferISST/Innamark