#include <algorithm>
#include <cstdint>
#include <iostream>
#include <vector>
#include "Algorithm1.h"

// One process owns one build; process exit reclaims upstream failed-build leaks.
int main() {
    int seed,n_positive,n_negative,n_query,configuration;
    if (!(std::cin>>seed>>n_positive>>n_negative>>n_query>>configuration)) return 10;
    if(n_positive<1000||n_negative<2*n_positive||n_query<0||configuration<0) return 11;
    auto key=[configuration](uint32_t index) {
        return int((index*uint32_t(1103515245)+uint32_t(12345)+uint32_t(104729)*configuration)&0x7fffffffU);
    };
    std::vector<int> positive(n_positive),negative(n_negative),queries(n_query);
    for(int i=0;i<n_positive;++i) positive[i]=key(i);
    for(int i=0;i<n_negative;++i) negative[i]=key(n_positive+i);
    for(auto &query:queries) if(!(std::cin>>query)) return 14;
    auto *filter=new ChainedFilter(seed);
    int bits=filter->build(positive.data(),n_positive,negative.data(),n_negative);
    std::cout<<bits<<'\n';
    if(bits<0) return 0;
    for(int query:queries) std::cout<<int(filter->query(query))<<'\n';
    return 0;
}
