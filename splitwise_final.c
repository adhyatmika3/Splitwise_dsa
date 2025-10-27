#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_USERS 20

typedef struct ExpenseNode {
    int payer;
    float amount;
    char desc[64];
    int participants[MAX_USERS];
    struct ExpenseNode* next;
} ExpenseNode;

typedef struct { char name[32]; } User;

User users[MAX_USERS];
int user_count = 0;
ExpenseNode* expense_head = NULL;
int expense_count = 0;

// ---------- Linked List Functions -----------
void add_expense_node(int payer, float amt, char* desc, int* participants) {
    ExpenseNode* e = malloc(sizeof(ExpenseNode));
    e->payer = payer;
    e->amount = amt;
    strncpy(e->desc, desc, 63);
    for(int i=0;i<MAX_USERS;i++) e->participants[i] = participants[i];
    e->next = NULL;
    if (expense_head == NULL)
        expense_head = e;
    else {
        ExpenseNode* curr = expense_head;
        while(curr->next) curr = curr->next;
        curr->next = e;
    }
    expense_count++;
}

void clear_expenses() {
    ExpenseNode* e = expense_head;
    while(e) {
        ExpenseNode* tmp = e->next;
        free(e);
        e = tmp;
    }
    expense_head = NULL;
    expense_count = 0;
}

// ---------- File I/O ----------
void save_state() {
    FILE *f = fopen("state.txt", "w");
    fprintf(f, "%d\n", user_count);
    for (int i=0; i<user_count; i++)
        fprintf(f, "%s\n", users[i].name);
    fprintf(f, "%d\n", expense_count);
    ExpenseNode* e = expense_head;
    while (e) {
        fprintf(f, "%d %.2f |%s|", e->payer, e->amount, e->desc);
        for (int i=0; i<user_count; i++)
            if (e->participants[i]) fprintf(f, " %d", i);
        fprintf(f, "\n");
        e = e->next;
    }
    fclose(f);
}

void load_state() {
    clear_expenses();
    FILE *f = fopen("state.txt", "r");
    if (!f) { user_count=0; expense_count=0; return; }
    fscanf(f, "%d\n", &user_count);
    for (int i=0;i<user_count;i++) {
        fgets(users[i].name,32,f);
        users[i].name[strcspn(users[i].name,"\r\n")]=0;
    }
    expense_count = 0;
    int cnt=0;
    if(fscanf(f, "%d\n", &cnt)!=1) return;
    char line[256];
    for(int e=0; e<cnt; e++) {
        fgets(line, sizeof(line), f);
        int payer;
        float amount;
        char desc[64]="";
        sscanf(line, "%d %f |", &payer, &amount);
        char *descStart = strchr(line, '|') + 1;
        char *descEnd = strchr(descStart, '|');
        int dlen = descEnd - descStart;
        strncpy(desc, descStart, dlen); desc[dlen] = '\0';
        int ps[MAX_USERS]={0};
        char *part = descEnd + 1;
        int idx;
        while (sscanf(part, "%d", &idx) == 1) {
            ps[idx] = 1;
            part = strchr(part, ' ');
            if (!part) break;
            ++part;
        }
        add_expense_node(payer, amount, desc, ps);
    }
    fclose(f);
}

void export_results() {
    FILE *b = fopen("balances.txt","w");
    float bals[MAX_USERS]={0};
    ExpenseNode* e = expense_head;
    while(e){
        int np=0; for(int i=0;i<user_count;i++) if(e->participants[i])np++;
        if(np==0){e=e->next;continue;}
        float share=e->amount/np;
        for(int i=0;i<user_count;i++){
            if(!e->participants[i]) continue;
            if(i==e->payer) bals[i]+=e->amount-share;
            else bals[i]-=share;
        }
        e=e->next;
    }
    for(int i=0;i<user_count;i++)
        fprintf(b,"%s: %.2f\n",users[i].name,bals[i]);
    fclose(b);
    FILE *h = fopen("history.txt","w");
    e = expense_head;
    while(e) {
        fprintf(h,"%s paid %.2f for [",users[e->payer].name,e->amount);
        int first=1;
        for(int i=0;i<user_count;i++){
            if(e->participants[i]){
                if(!first) fprintf(h," & ");
                fprintf(h, "%s", users[i].name);
                first=0;
            }
        }
        fprintf(h,"] %s\n",e->desc);
        e = e->next;
    }
    fclose(h);
}

void clear_all_files() {
    FILE *f = fopen("state.txt", "w");
    if (f) { fprintf(f, "0\n0\n"); fclose(f); }
    f = fopen("balances.txt", "w");
    if (f) fclose(f);
    f = fopen("history.txt", "w");
    if (f) fclose(f);
}

// -------- Main ---------
int main(int argc, char** argv) {
    if(argc>1 && strcmp(argv[1],"clear_all")==0) {
        user_count=0; clear_expenses(); memset(users,0,sizeof(users));
        clear_all_files();
        return 0;
    }
    load_state();
    if(argc>1 && strcmp(argv[1],"add_user")==0 && argc>2) {
        strncpy(users[user_count++].name, argv[2], 31);
    } else if(argc>1 && strcmp(argv[1],"add_expense")==0 && argc>5) {
        int payer=atoi(argv[2]);
        float amt=atof(argv[3]);
        char* desc=argv[4];
        int ps[MAX_USERS]={0};
        for(int i=5;i<argc;i++) ps[atoi(argv[i])] = 1;
        ps[payer]=1;
        add_expense_node(payer, amt, desc, ps);
    }
    save_state();
    export_results();
    return 0;
}
